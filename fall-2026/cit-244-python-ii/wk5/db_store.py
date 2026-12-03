"""
SimpleBankOrderly - MySQL persistence module.
Version: 1.8.0

Week 6 requirement: store each customer's name, address, account number, and
balance in MySQL, while the transaction audit trail stays in transactions.txt.

    MySqlAccountStore -> owns the `customers` table; same method surface as
                         AccountStore, so BankService can swap file storage
                         for the database with no change to its own code.
    build_default_account_store() -> DB-first factory that falls back to the
                         file-backed AccountStore when MySQL is unavailable.

v1.8.0 hardening (testing audit):
    - table names are validated against a real SQL identifier pattern;
    - a `CHECK (balance >= 0)` constraint is created on the customers table
      (ensure_constraints() also upgrades an existing table);
    - connect is retried once after a reconnect on a dropped connection, then
      raises ConnectionLostError;
    - every mysql.connector error is translated into a StorageError (values are
      never leaked raw into a GUI callback);
    - apply_transaction() performs a locked (SELECT ... FOR UPDATE) read-modify-
      write in one transaction so concurrent withdrawals cannot lose updates.

Safety / design notes:
    - money is bound as decimal.Decimal (never float) to match the whole app.
    - every VALUE uses a %s placeholder - no string-formatted SQL, so user input
      can never be interpreted as SQL. The only interpolated fragment is the
      table name, which is validated as a bare identifier.
    - auth defaults to the local unix socket as the OS user "jar" with no
      password (setup note section 3A); every field is env-overridable, and
      setting BANK_DB_HOST switches to TCP with a password.

Limitations:
    - the address is stored as-is and is OPTIONAL in the app; a blank keeps the
      DEFAULT_ADDRESS placeholder because the column is NOT NULL.
    - the reconnect+retry is deliberately SINGLE-shot; repeated drops surface a
      ConnectionLostError rather than looping forever.
    - a connection injected by a test cannot be reconnected (config is unknown),
      so a drop there becomes a ConnectionLostError.
    - socket auth is local-only and password-less; not for anything network-facing.
"""

__version__ = "1.8.0"

import os
import re
import warnings
from decimal import Decimal

from storage_errors import ConnectionLostError, StorageError

try:
    import mysql.connector
    MYSQL_CONNECTOR_AVAILABLE = True
except ImportError:  # lets the app/tests import this module without the driver
    mysql = None
    MYSQL_CONNECTOR_AVAILABLE = False

from customer import (ACCOUNT_FILE_NAME, DEFAULT_ADDRESS, STARTING_ACCOUNT_NUMBER,
                      TRANSACTION_TYPES, Customer, as_money)

# NOTABLE: the table is named in one place and MUST match this pattern - the
# only thing interpolated into SQL rather than parameterised.
DEFAULT_TABLE_NAME = "customers"
_TABLE_NAME_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

# NOTABLE: the non-negative-balance guard lives in the schema as well as in the
# domain, so a direct INSERT/UPDATE can never store an overdraft. Constraint
# names are unique PER SCHEMA in MySQL, so the name is derived from the table
# (otherwise a test table and the real table could not both carry the check).
BALANCE_CHECK_TEMPLATE = "chk_{table_name}_balance_nonneg"


def balance_check_name(table_name):
    """Schema-unique CHECK constraint name for a given table."""
    return BALANCE_CHECK_TEMPLATE.format(table_name=_validate_table_name(table_name))


# NOTABLE: the schema mirrors the setup note plus the v1.8.0 balance CHECK.
# address is NEW vs the old text file; balance is DECIMAL so money stays exact.
CUSTOMERS_TABLE_SQL = (
    "CREATE TABLE IF NOT EXISTS {table_name} ("
    "account_number INT PRIMARY KEY, "
    "last_name VARCHAR(64) NOT NULL, "
    "first_name VARCHAR(64) NOT NULL, "
    "middle_name VARCHAR(64) NULL, "
    "address VARCHAR(255) NOT NULL, "
    "balance DECIMAL(12,2) NOT NULL DEFAULT 0.00, "
    "CONSTRAINT {check_name} CHECK (balance >= 0)"
    ")"
)

# NOTABLE: default connection matches the project's NixOS MySQL setup - the
# local unix socket, OS user "jar" (socket auth, no password), database "bank".
DEFAULT_SOCKET_PATH = "/run/mysqld/mysqld.sock"
DEFAULT_DATABASE_NAME = "bank"
DEFAULT_DATABASE_USER = "jar"

# errno values mysql uses when the server/connection is gone.
CONNECTION_ERROR_NUMBERS = frozenset({2006, 2013, 2055, 0})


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
    """Reject anything that is not a bare SQL identifier (the one value that is
    interpolated rather than parameterised).

    NOTABLE (v1.8.0): tightened from a loose isalnum() check to a real
    identifier pattern, which also rejects a name that merely starts with a
    digit (invalid unquoted in SQL).
    """
    if not isinstance(table_name, str) or not _TABLE_NAME_PATTERN.match(table_name):
        raise ValueError(f"Unsafe table name: {table_name!r}")
    return table_name


class MySqlAccountStore:
    """Database-backed customer storage; a drop-in for AccountStore."""

    def __init__(self, config=None, connection=None, table_name=DEFAULT_TABLE_NAME,
                 connector=None):
        self.table_name = _validate_table_name(table_name)
        self.connection = connection
        self._owns_connection = connection is None
        # NOTABLE: the connector is injectable so tests can drive reconnect/retry
        # without a real server; production uses mysql.connector.connect.
        self._connector = connector
        if self._connector is None and MYSQL_CONNECTOR_AVAILABLE:
            self._connector = mysql.connector.connect
        if connection is None:
            if not MYSQL_CONNECTOR_AVAILABLE:
                raise RuntimeError(
                    "mysql-connector-python is not installed; cannot open the "
                    "bank database.")
            self.config = config or default_connection_config()
            self.connection = self._connector(**self.config)
        else:
            self.config = config

    # ------------------------- error handling / retry -------------------------
    @staticmethod
    def _friendly_message(error):
        """Human-readable text for a mysql error (used in StorageError)."""
        error_number = getattr(error, "errno", None)
        if error_number == 2006:
            return "Database connection lost (server went away)"
        if error_number == 2013:
            return "Database connection lost (server lost during query)"
        if error_number == 2055:
            return "Database connection lost"
        if error_number == 1048:
            return "Database rejected the record: a required column was empty"
        if error_number == 1062:
            return "Database rejected the record: duplicate account number"
        if error_number == 1406:
            return "Database rejected the record: value too long for a column"
        if error_number == 3819:
            return "Database rejected the record: balance cannot be negative"
        return f"Database error: {error}"

    @staticmethod
    def _is_connection_error(error):
        """True when the error means the connection dropped (retry-worthy)."""
        if MYSQL_CONNECTOR_AVAILABLE and isinstance(
                error, (mysql.connector.errors.OperationalError,
                        mysql.connector.errors.InterfaceError)):
            return True
        return getattr(error, "errno", None) in CONNECTION_ERROR_NUMBERS

    def _reconnect(self):
        """Open a fresh connection - only possible when this store owns one."""
        if not self._owns_connection or self._connector is None or self.config is None:
            raise ConnectionLostError(
                "Database connection lost and cannot be re-established")
        try:
            self.connection.close()
        except Exception:  # old handle may already be dead
            pass
        self.connection = self._connector(**self.config)

    def _execute_with_retry(self, operation):
        """Run `operation`, reconnecting and retrying ONCE on a dropped link.

        Any non-connection mysql error (constraint/typing) is translated to a
        StorageError immediately; a persistent connection error becomes a
        ConnectionLostError. Nothing raw escapes to the caller.
        """
        try:
            return operation()
        except mysql.connector.Error as first_error:
            if not self._is_connection_error(first_error):
                raise StorageError(self._friendly_message(first_error)) from first_error
            try:
                self._reconnect()
            except StorageError:
                raise
            except Exception as reconnect_error:
                raise ConnectionLostError(
                    self._friendly_message(first_error)) from reconnect_error
            try:
                return operation()
            except mysql.connector.Error as retry_error:
                if self._is_connection_error(retry_error):
                    raise ConnectionLostError(
                        self._friendly_message(retry_error)) from retry_error
                raise StorageError(
                    self._friendly_message(retry_error)) from retry_error

    # ------------------------- schema / startup -------------------------
    def _create_table_operation(self):
        cursor = self.connection.cursor()
        try:
            cursor.execute(CUSTOMERS_TABLE_SQL.format(
                table_name=self.table_name,
                check_name=balance_check_name(self.table_name)))
            self.connection.commit()
        finally:
            cursor.close()

    def _ensure_balance_check_operation(self):
        check_name = balance_check_name(self.table_name)
        cursor = self.connection.cursor()
        try:
            cursor.execute(
                "SELECT COUNT(*) FROM information_schema.TABLE_CONSTRAINTS "
                "WHERE CONSTRAINT_SCHEMA = DATABASE() AND TABLE_NAME = %s "
                "AND CONSTRAINT_NAME = %s",
                (self.table_name, check_name))
            (existing_count,) = cursor.fetchone()
            if not existing_count:
                cursor.execute(
                    f"ALTER TABLE {self.table_name} "
                    f"ADD CONSTRAINT {check_name} CHECK (balance >= 0)")
                self.connection.commit()
        finally:
            cursor.close()

    def ensure_constraints(self):
        """Add the non-negative balance CHECK to the table when missing.

        NOTABLE (v1.8.0): CREATE TABLE IF NOT EXISTS does not touch an existing
        table, so an older `customers` table is upgraded here on startup.
        """
        self._execute_with_retry(self._ensure_balance_check_operation)

    def ensure_schema(self):
        """Create the customers table when missing, then ensure constraints."""
        self._execute_with_retry(self._create_table_operation)
        self.ensure_constraints()

    # NOTABLE: AccountStore's method name, kept so BankService.startup() needs
    # no changes. For this store "ensure the file exists" means "ensure schema".
    def ensure_file_exists(self):
        self.ensure_schema()

    # ------------------------- reads -------------------------
    def read_all_accounts(self):
        """Every customer as a Customer object, ordered by account number."""
        def operation():
            cursor = self.connection.cursor(dictionary=True)
            try:
                cursor.execute(
                    f"SELECT account_number, last_name, first_name, middle_name, "
                    f"address, balance FROM {self.table_name} "
                    f"ORDER BY account_number")
                rows = [self._row_to_customer(row) for row in cursor.fetchall()]
            finally:
                cursor.close()
            # NOTABLE (v1.9.0): with autocommit disabled a plain SELECT leaves
            # an implicit transaction open; commit it so the read never holds a
            # metadata lock that would block a later DROP TABLE on another link.
            self.connection.commit()
            return rows
        return self._execute_with_retry(operation)

    def find_account(self, account_number):
        """Return the Customer for an account number, or None when absent."""
        def operation():
            cursor = self.connection.cursor(dictionary=True)
            try:
                cursor.execute(
                    f"SELECT account_number, last_name, first_name, middle_name, "
                    f"address, balance FROM {self.table_name} "
                    f"WHERE account_number = %s", (account_number,))
                row = cursor.fetchone()
                customer = self._row_to_customer(row) if row else None
            finally:
                cursor.close()
            # NOTABLE (v1.9.0): see read_all_accounts - a read must not leave an
            # implicit transaction open.
            self.connection.commit()
            return customer
        return self._execute_with_retry(operation)

    def next_account_number(self):
        """MAX(account_number) + 1, or STARTING_ACCOUNT_NUMBER on an empty table.

        NOTABLE: the file store took this from the LAST line; the database uses
        MAX so it is order-independent and survives deletions.
        """
        def operation():
            cursor = self.connection.cursor()
            try:
                cursor.execute(f"SELECT MAX(account_number) FROM {self.table_name}")
                max_value = cursor.fetchone()[0]
            finally:
                cursor.close()
            # NOTABLE (v1.9.0): see read_all_accounts - close the implicit
            # transaction opened by the SELECT.
            self.connection.commit()
            if max_value is None:
                return STARTING_ACCOUNT_NUMBER
            return int(max_value) + 1
        return self._execute_with_retry(operation)

    # ------------------------- writes -------------------------
    def _insert_operation(self, customer):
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

    def add_account(self, customer):
        """INSERT one Customer (parameterised; balance bound as Decimal)."""
        self._execute_with_retry(lambda: self._insert_operation(customer))

    # NOTABLE (week 6 outline): the explicit field-level create. Wraps the
    # Customer construction so callers (and the migration) can insert from raw
    # field values without building a Customer themselves.
    def add_customer(self, account_number, last_name, first_name, middle_name,
                     address, balance):
        new_customer = Customer(first_name, middle_name, last_name,
                                account_number, balance, address=address)
        self.add_account(new_customer)
        return new_customer

    def _update_balance_operation(self, account_number, new_balance):
        cursor = self.connection.cursor()
        try:
            cursor.execute(
                f"UPDATE {self.table_name} SET balance = %s "
                f"WHERE account_number = %s",
                (as_money(new_balance), account_number))
            self.connection.commit()
        finally:
            cursor.close()

    def update_balance(self, account_number, new_balance):
        """UPDATE one row's balance (quantized Decimal, parameterised)."""
        self._execute_with_retry(
            lambda: self._update_balance_operation(account_number, new_balance))

    # NOTABLE (v1.6.0): the Update Account SQL - the mutable identity fields
    # (names + address) for one row. Balance and account_number are deliberately
    # not touched, and every value is a %s placeholder.
    def _update_account_operation(self, customer):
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

    def update_account(self, customer):
        """UPDATE one row's names and address; balance left unchanged."""
        self._execute_with_retry(lambda: self._update_account_operation(customer))

    # NOTABLE (v1.9.0): parameterised DELETE by primary key - no values are
    # interpolated (only the validated table name), matching every other write.
    def _delete_account_operation(self, account_number):
        cursor = self.connection.cursor()
        try:
            cursor.execute(
                f"DELETE FROM {self.table_name} WHERE account_number = %s",
                (account_number,))
            self.connection.commit()
        finally:
            cursor.close()

    def delete_account(self, account_number):
        """DELETE one row by account number (parameterised)."""
        self._execute_with_retry(
            lambda: self._delete_account_operation(account_number))

    # NOTABLE (v1.8.0): the atomic transaction path. A row lock (FOR UPDATE) is
    # held for the whole read-modify-write, so two concurrent withdrawals can
    # never both act on the same starting balance (no lost update / overdraft).
    def _apply_transaction_operation(self, account_number, amount, transaction_type):
        cursor = self.connection.cursor(dictionary=True)
        try:
            # NOTABLE: with autocommit disabled a prior SELECT leaves an implicit
            # transaction open; clear it so start_transaction() does not raise
            # "Transaction already in progress".
            self.connection.rollback()
            self.connection.start_transaction()
            cursor.execute(
                f"SELECT account_number, last_name, first_name, middle_name, "
                f"address, balance FROM {self.table_name} "
                f"WHERE account_number = %s FOR UPDATE", (account_number,))
            row = cursor.fetchone()
            if row is None:
                self.connection.rollback()
                return False, "Account ID not found", None
            customer = self._row_to_customer(row)
            if transaction_type == TRANSACTION_TYPES[0]:      # "Deposit"
                succeeded, message = customer.deposit(amount)
            else:
                succeeded, message = customer.withdraw(amount)
            if not succeeded:
                self.connection.rollback()
                return False, message, customer
            cursor.execute(
                f"UPDATE {self.table_name} SET balance = %s "
                f"WHERE account_number = %s",
                (customer.current_balance, account_number))
            self.connection.commit()
            return True, message, customer
        except mysql.connector.Error:
            self.connection.rollback()
            raise
        finally:
            cursor.close()

    def apply_transaction(self, account_number, amount, transaction_type):
        """Locked read-modify-write of one balance; returns (ok, message, customer)."""
        return self._execute_with_retry(
            lambda: self._apply_transaction_operation(
                account_number, amount, transaction_type))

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
    """Ops entry point: `python3 db_store.py --init [--upgrade-schema] [--migrate]`."""
    import argparse
    parser = argparse.ArgumentParser(
        description="SimpleBankOrderly MySQL store (v1.8.0)")
    parser.add_argument("--init", action="store_true",
                        help="create the customers table if it does not exist")
    parser.add_argument("--upgrade-schema", action="store_true",
                        help="add the non-negative balance CHECK to an existing table")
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
        print(f"Ensured table `{args.table}` and its non-negative balance CHECK.")
        if args.migrate:
            migrated = database_store.migrate_from_account_file(args.account_file)
            print(f"Migrated {migrated} account(s) from {args.account_file}.")
    finally:
        database_store.close()


if __name__ == "__main__":
    _run_cli()
