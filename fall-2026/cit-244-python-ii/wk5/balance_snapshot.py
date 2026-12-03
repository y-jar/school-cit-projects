"""
SimpleBankOrderly - Balance snapshot module.
Version: 1.9.0

Recovery aid for a MySQL outage: writes balances.txt with every account's
last known balance, so the app can reconcile against transactions.txt even if
the database later becomes unreachable.

Layout (names are letters-only, so the line is comma-safe; address omitted):
    account_number,first_name,last_name,balance,snapshot_timestamp

NOTABLE: TIMESTAMP_FORMAT is imported from customer.py - the shared base this
module and bank_store.py both already depend on - so the snapshot and the
transaction log always share one timestamp format without a duplicate or a
cycle.
"""

__version__ = "1.9.0"

from datetime import datetime

from customer import BALANCE_SNAPSHOT_FILE_NAME, TIMESTAMP_FORMAT, as_money


def export_balance_snapshot(account_store,
                            snapshot_path=BALANCE_SNAPSHOT_FILE_NAME,
                            clock=datetime.now):
    """Write every current balance to snapshot_path; return the line count."""
    timestamp_text = clock().strftime(TIMESTAMP_FORMAT)
    customers = account_store.read_all_accounts()
    with open(snapshot_path, "w", encoding="utf-8") as snapshot_file:
        for customer in customers:
            snapshot_file.write(
                f"{customer.account_number},{customer.first_name},"
                f"{customer.last_name},{as_money(customer.current_balance):.2f},"
                f"{timestamp_text}\n")
    return len(customers)
