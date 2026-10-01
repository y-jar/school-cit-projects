"""
SimpleBankOrderly - MySQL persistence module.
Version: 1.6.0

Week 6 requirement: store each customer's name, address, account number, and
balance in MySQL, while the transaction audit trail stays in transactions.txt.

    MySqlAccountStore -> owns the `customers` table; same method surface as
                         AccountStore, so BankService can swap file storage
                         for the database with no change to its own code.
    build_default_account_store() -> DB-first factory that falls back to the
                         file-backed AccountStore when MySQL is unavailable.

Why a drop-in AccountStore replacement (and not a new service class):
    BankService only ever calls ensure_file_exists / read_all_accounts /
    find_account / next_account_number / add_account / update_balance /
    update_account. Keeping exactly those method names means the whole app
    (controller + GUI + tests) keeps working while the storage engine
    underneath changes. The one alias, add_customer(...), is the explicit
    field-level insert the week 6 outline asked for.

Schema (docjar/notebin/wk6/mysql-setup.txt section 4):
    customers(account_number PK, last_name, first_name, middle_name,
              address, balance DECIMAL(12,2))

Safety / design notes:
    - money is bound as decimal.Decimal (never float) to match the whole app.
    - every value uses a %s placeholder - no string-formatted SQL, so user
      input can never be interpreted as SQL (the account table columns are the
      only f-string fragment, and the table name is validated as an identifier).
    - auth defaults to the local unix socket as the OS user "jar" with no
      password (setup note section 3A); every field is env-overridable, and
      setting BANK_DB_HOST switches to TCP with a password.

Limitations (also in the week 6 notes):
    - the address is stored as-is and is OPTIONAL in the app; a blank keeps the
      DEFAULT_ADDRESS placeholder because the column is NOT NULL.
    - socket auth is local-only and password-less: fine for this project, not
      for anything network-facing.
    - the database data itself lives in /var/lib/mysql and is NOT in git; it is
      backed up only by the host's nightly mysqldump.
"""

__version__ = "1.6.0"

import os
import warnings
from decimal import Decimal

try:
    import mysql.connector
    MYSQL_CONNECTOR_AVAILABLE = True
except ImportError:  # lets the app/tests import this module without the driver
    mysql = None
    MYSQL_CONNECTOR_AVAILABLE = False

from customer import (ACCOUNT_FILE_NAME, DEFAULT_ADDRESS, STARTING_ACCOUNT_NUMBER,
                      Customer, as_money)

# NOTABLE: the table is named in one place and the name is validated as a bare
# identifier before it is ever interpolated into SQL (see _validate_table_name).
DEFAULT_TABLE_NAME = "customers"

# NOTABLE: the schema mirrors the setup note exactly. address is NEW vs the old
# text file; balance is DECIMAL so money stays exact (matches as_money()).
CUSTOMERS_TABLE_SQL = (
    "CREATE TABLE IF NOT EXISTS {table_name} ("
    "account_number INT PRIMARY KEY, "
    "last_name VARCHAR(64) NOT NULL, "
    "first_name VARCHAR(64) NOT NULL, "
    "middle_name VARCHAR(64) NULL, "
    "address VARCHAR(255) NOT NULL, "
    "balance DECIMAL(12,2) NOT NULL DEFAULT 0.00"
    ")"
)

# NOTABLE: default connection matches the project's NixOS MySQL setup - the
# local unix socket, OS user "jar" (socket auth, no password), database "bank".
DEFAULT_SOCKET_PATH = "/run/mysqld/mysqld.sock"
DEFAULT_DATABASE_NAME = "bank"
DEFAULT_DATABASE_USER = "jar"


def default_connection_config():
    """Build the mysql.connector.connect() kwargs from the environment.

    Defaults reproduce the setup note's socket connection. Set BANK_DB_HOST to
    switch to TCP (host/port/password) instead of the local socket.
    """
    if os.environ.get("BANK_DB_HOST"):
        return {
            "host": os.environ["BANK_DB_HOST"],
            "port": int(os.environ.get("BANK_DB_PORT", "3306")),
            "user": os.environ.get("BANK_DB_USER", DEFAULT_DATABASE_USER),
            "password": os.environ.get("BANK_DB_PASSWORD", ""),
            "database": os.environ.get("BANK_DB_NAME", DEFAULT_DATABASE_NAME),
        }
    return {
        "unix_socket": os.environ.get("BANK_DB_SOCKET", DEFAULT_SOCKET_PATH),
        "user": os.environ.get("BANK_DB_USER", DEFAULT_DATABASE_USER),
        "database": os.environ.get("BANK_DB_NAME", DEFAULT_DATABASE_NAME),
    }


def _validate_table_name(table_name):
    """Reject anything that is not a plain SQL identifier (defence in depth -
    the table name is the one thing interpolated rather than parameterised)."""
    if not table_name or not table_name.replace("_", "").isalnum():
        raise ValueError(f"Unsafe table name: {table_name!r}")
    return table_name


class MySqlAccountStore:
    """Database-backed customer storage; a drop-in for AccountStore."""

    def __init__(self, config=None, connection=None, table_name=DEFAULT_TABLE_NAME):
        self.table_name = _validate_table_name(table_name)
        self.connection = connection
        self._owns_connection = connection is None
        if connection is None:
            if not MYSQL_CONNECTOR_AVAILABLE:
                raise RuntimeError(
                    "mysql-connector-python is not installed; cannot open the "
                    "bank database.")
            self.config = config or default_connection_config()
            self.connection = mysql.connector.connect(**self.config)

    # ------------------------- schema / startup -------------------------
    def ensure_schema(self):
        """Create the customers table when missing (startup behavior)."""
        cursor = self.connection.cursor()
        try:
            cursor.execute(CUSTOMERS_TABLE_SQL.format(table_name=self.table_name))
            self.connection.commit()
        finally:
            cursor.close()

    # NOTABLE: AccountStore's method name, kept so BankService.startup() needs
    # no changes. For this store "ensure the file exists" means "ensure schema".
    def ensure_file_exists(self):
        self.ensure_schema()

    # ------------------------- reads -------------------------
    def read_all_accounts(self):
        """Every customer as a Customer object, ordered by account number."""
        cursor = self.connection.cursor(dictionary=True)
        try:
            cursor.execute(
                f"SELECT account_number, last_name, first_name, middle_name, "
                f"address, balance FROM {self.table_name} "
                f"ORDER BY account_number")
            return [self._row_to_customer(row) for row in cursor.fetchall()]
        finally:
            cursor.close()

    def find_account(self, account_number):
        """Return the Customer for an account number, or None when absent."""
        cursor = self.connection.cursor(dictionary=True)
        try:
            cursor.execute(
                f"SELECT account_number, last_name, first_name, middle_name, "
                f"address, balance FROM {self.table_name} "
                f"WHERE account_number = %s", (account_number,))
            row = cursor.fetchone()
            return self._row_to_customer(row) if row else None
        finally:
            cursor.close()

    def next_account_number(self):
        """MAX(account_number) + 1, or STARTING_ACCOUNT_NUMBER on an empty table.

        NOTABLE: the file store took this from the LAST line; the database uses
        MAX so it is order-independent and survives deletions.
        """
        cursor = self.connection.cursor()
        try:
            cursor.execute(f"SELECT MAX(account_number) FROM {self.table_name}")
            max_value = cursor.fetchone()[0]
        finally:
            cursor.close()
        if max_value is None:
            return STARTING_ACCOUNT_NUMBER
        return int(max_value) + 1

    # ------------------------- writes -------------------------
    def add_account(self, customer):
        """INSERT one Customer (parameterised; balance bound as Decimal)."""
        cursor = self.connection.cursor()
        try:
            cursor.execute(
                f"INSERT INTO {self.table_name} "
                f"(account_number, last_name, first_name, middle_name, address, balance) "
                f"VALUES (%s, %s, %s, %s, %s, %s)",
                (customer.account_number, customer.last_name, customer.first_name,
                 customer.middle_name, customer.address,
                 Decimal(customer.current_balance)))
            self.connection.commit()
        finally:
            cursor.close()

    # NOTABLE (week 6 outline): the explicit field-level create. Wraps the
    # Customer construction so callers (and the migration) can insert from raw
    # field values without building a Customer themselves.
    def add_customer(self, account_number, last_name, first_name, middle_name,
                     address, balance):
        new_customer = Customer(first_name, middle_name, last_name,
                                account_number, balance, address=address)
        self.add_account(new_customer)
        return new_customer

    def update_balance(self, account_number, new_balance):
        """UPDATE one row's balance (quantized Decimal, parameterised)."""
        cursor = self.connection.cursor()
        try:
            cursor.execute(
                f"UPDATE {self.table_name} SET balance = %s "
                f"WHERE account_number = %s",
                (as_money(new_balance), account_number))
            self.connection.commit()
        finally:
            cursor.close()

    # NOTABLE (v1.6.0): the Update Account SQL - the mutable identity fields
    # (names + address) for one row. Balance and account_number are deliberately
    # not touched, and every value is a %s placeholder.
    def update_account(self, customer):
        """UPDATE one row's names and address; balance left unchanged."""
        cursor = self.connection.cursor()
        try:
            cursor.execute(
                f"UPDATE {self.table_name} SET last_name = %s, first_name = %s, "
                f"middle_name = %s, address = %s WHERE account_number = %s",
                (customer.last_name, customer.first_name, customer.middle_name,
                 customer.address, customer.account_number))
            self.connection.commit()
        finally:
            cursor.close()

    # ------------------------- migration -------------------------
    def migrate_from_account_file(self, account_file_path=ACCOUNT_FILE_NAME,
                                  default_address=DEFAULT_ADDRESS):
        """Import the legacy accounts.txt lines into the customers table.

        The old file had no address, so each migrated record gets the
        default_address placeholder. Returns the number of rows inserted.
        """
        migrated_count = 0
        with open(account_file_path, "r", encoding="utf-8") as account_file:
            for record_line in account_file:
                record_fields = record_line.strip().split(",")
                if len(record_fields) != 5:
                    continue  # same skip-blank/malformed rule as AccountStore
                self.add_customer(
                    int(record_fields[0]), record_fields[1], record_fields[2],
                    record_fields[3], default_address, record_fields[4])
                migrated_count += 1
        return migrated_count

    def close(self):
        """Close the connection - only if this store opened it."""
        if self._owns_connection and self.connection is not None:
            self.connection.close()
            self.connection = None

    @staticmethod
    def _row_to_customer(row):
        """Map a dictionary cursor row onto the Customer domain object."""
        return Customer(
            first_name=row["first_name"],
            middle_name=row["middle_name"] or "",
            last_name=row["last_name"],
            account_number=row["account_number"],
            current_balance=Decimal(row["balance"]),
            address=row["address"] or DEFAULT_ADDRESS,
        )


# NOTABLE: the app's DB-first entry point. Any failure to reach MySQL (driver
# missing, server down) degrades to the file store with a warned reason, so the
# GUI still opens on a machine without a database.
def build_default_account_store():
    """Return a MySQL store, or a file AccountStore when MySQL is unavailable."""
    from bank_store import AccountStore  # local import avoids an import cycle
    if not MYSQL_CONNECTOR_AVAILABLE:
        warnings.warn(
            "mysql-connector-python is not installed; falling back to the "
            "file-backed AccountStore.", RuntimeWarning)
        return AccountStore()
    try:
        database_store = MySqlAccountStore()
        database_store.ensure_schema()
        return database_store
    except Exception as connection_error:  # driver/connection/schema failure
        warnings.warn(
            f"MySQL unavailable ({connection_error}); falling back to the "
            f"file-backed AccountStore.", RuntimeWarning)
        return AccountStore()


def _run_cli():
    """Tiny ops entry point: `python3 db_store.py --init [--migrate]`."""
    import argparse
    parser = argparse.ArgumentParser(
        description="SimpleBankOrderly MySQL store (v1.5.0)")
    parser.add_argument("--init", action="store_true",
                        help="create the customers table if it does not exist")
    parser.add_argument("--migrate", action="store_true",
                        help="import accounts.txt rows into the customers table")
    parser.add_argument("--account-file", default=ACCOUNT_FILE_NAME,
                        help="legacy account file to migrate (default accounts.txt)")
    parser.add_argument("--table", default=DEFAULT_TABLE_NAME,
                        help="target table name (default customers)")
    args = parser.parse_args()

    if not MYSQL_CONNECTOR_AVAILABLE:
        raise SystemExit("mysql-connector-python is not installed; install it "
                         "via shell.nix (python3Packages.mysql-connector).")

    database_store = MySqlAccountStore(table_name=args.table)
    try:
        database_store.ensure_schema()
        print(f"Ensured table `{args.table}`.")
        if args.migrate:
            migrated = database_store.migrate_from_account_file(args.account_file)
            print(f"Migrated {migrated} account(s) from {args.account_file}.")
    finally:
        database_store.close()


if __name__ == "__main__":
    _run_cli()
