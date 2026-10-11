"""
SimpleBankOrderly - Balance snapshot module.
Version: 1.9.0

Recovery aid for a MySQL outage: writes balances.txt with every account's
last known balance, so the app can reconcile against transactions.txt even if
the database later becomes unreachable.

Layout (names are letters-only, so the line is comma-safe; address omitted):
    account_number,first_name,last_name,balance,snapshot_timestamp

NOTABLE: this module must NOT import bank_store (bank_store imports THIS
module), so TIMESTAMP_FORMAT is duplicated here, kept identical on purpose.
"""

__version__ = "1.9.0"

from datetime import datetime

from customer import BALANCE_SNAPSHOT_FILE_NAME, as_money

# Matches bank_store.TIMESTAMP_FORMAT; local only to avoid an import cycle.
SNAPSHOT_TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"


def export_balance_snapshot(account_store,
                            snapshot_path=BALANCE_SNAPSHOT_FILE_NAME,
                            clock=datetime.now):
    """Write every current balance to snapshot_path; return the line count."""
    timestamp_text = clock().strftime(SNAPSHOT_TIMESTAMP_FORMAT)
    customers = account_store.read_all_accounts()
    with open(snapshot_path, "w", encoding="utf-8") as snapshot_file:
        for customer in customers:
            snapshot_file.write(
                f"{customer.account_number},{customer.first_name},"
                f"{customer.last_name},{as_money(customer.current_balance):.2f},"
                f"{timestamp_text}\n")
    return len(customers)
