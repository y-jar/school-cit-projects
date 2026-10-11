"""
SimpleBankOrderly - Shared test helpers, doubles, and factories.
Version: 1.8.0

Imported by conftest.py (to build fixtures) and by the test modules (for the
plain helper functions). Keeping these out of the test files lets
test_bank.py and test_audit.py share one definition of the fake clock, the
bank harness, the file-inspection helpers, and the in-memory stub store.
"""

__version__ = "1.8.0"

import threading
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from customer import (DEFAULT_ADDRESS, STARTING_ACCOUNT_NUMBER, TRANSACTION_TYPES,
                      Customer, as_money)
from storage_errors import StorageError

# NOTABLE: the DB tests never touch the real `customers` table - they use a
# throwaway table created and dropped by the fixture.
DB_TEST_TABLE = "customers_test"

# NOTABLE: a frozen clock makes every timestamp assertion exact and removes
# the last hidden datetime.now() dependency from the test path.
FIXED_TIME = datetime(2026, 1, 2, 3, 4, 5)


class FakeClock:
    """Deterministic stand-in for datetime.now (callable, like the real one)."""

    def __init__(self, fixed_time=FIXED_TIME):
        self.fixed_time = fixed_time

    def __call__(self):
        return self.fixed_time


@dataclass
class BankHarness:
    """Everything a test needs to inspect one isolated bank."""

    service: object
    account_file: object
    log_file: object
    clock: FakeClock


def read_file_lines(file_path):
    """Non-blank lines of a data file, newline-stripped."""
    with open(file_path, "r", encoding="utf-8") as data_file:
        return [line.rstrip("\n") for line in data_file if line.strip()]


def stored_balance(harness, account_number):
    """Current balance for an account as written on file (Decimal).

    The record is 6 fields, so balance is index 5
    (number,last,first,middle,address,balance).
    """
    for record_line in read_file_lines(harness.account_file):
        record_fields = record_line.split(",")
        if record_fields[0] == str(account_number):
            return Decimal(record_fields[5])
    return None


def last_log_entry(harness):
    """Most recent transactions.txt entry, or empty string."""
    log_lines = read_file_lines(harness.log_file)
    return log_lines[-1] if log_lines else ""


def make_customer(first_name="John", middle_name="A", last_name="Doe",
                  account_number=1000, current_balance="500.00",
                  address=DEFAULT_ADDRESS):
    """Factory for a Customer with sensible defaults (override per test)."""
    return Customer(first_name, middle_name, last_name, account_number,
                    current_balance, address=address)


# NOTABLE: a small reusable roster for parametrized tests that need several
# distinct customers without caring about exact values.
DUMMY_CUSTOMER_SPECS = (
    {"first_name": "John", "middle_name": "A", "last_name": "Doe",
     "account_number": 1000, "current_balance": "500.00"},
    {"first_name": "park", "middle_name": "h", "last_name": "j",
     "account_number": 1001, "current_balance": "100.00"},
    {"first_name": "Ann", "middle_name": "", "last_name": "Lee",
     "account_number": 1002, "current_balance": "75.00"},
)


def dummy_customers():
    """One Customer per DUMMY_CUSTOMER_SPECS entry."""
    return [make_customer(**spec) for spec in DUMMY_CUSTOMER_SPECS]


class StubAccountStore:
    """In-memory AccountStore stand-in with per-method failure injection.

    `fail_on` maps a method name to either an exception instance or a zero-arg
    callable returning one; the method raises it instead of doing work. This is
    how the graceful-failure tests simulate a database blow-up without MySQL.
    """

    def __init__(self, customers=None, fail_on=None):
        self._lock = threading.RLock()
        self._customers = {}
        for customer in (customers if customers is not None else dummy_customers()):
            self._customers[customer.account_number] = customer
        self.fail_on = dict(fail_on or {})

    def _maybe_fail(self, method_name):
        if method_name in self.fail_on:
            configured = self.fail_on[method_name]
            raise configured() if callable(configured) else configured

    # ---- AccountStore interface ----
    def ensure_file_exists(self):
        self._maybe_fail("ensure_file_exists")

    def read_all_accounts(self):
        self._maybe_fail("read_all_accounts")
        with self._lock:
            return sorted(self._customers.values(), key=lambda c: c.account_number)

    def find_account(self, account_number):
        self._maybe_fail("find_account")
        with self._lock:
            return self._customers.get(account_number)

    def next_account_number(self):
        self._maybe_fail("next_account_number")
        with self._lock:
            if not self._customers:
                return STARTING_ACCOUNT_NUMBER
            return max(self._customers) + 1

    def add_account(self, customer):
        self._maybe_fail("add_account")
        with self._lock:
            self._customers[customer.account_number] = customer

    def update_balance(self, account_number, new_balance):
        self._maybe_fail("update_balance")
        with self._lock:
            self._customers[account_number].current_balance = as_money(new_balance)

    def update_account(self, customer):
        self._maybe_fail("update_account")
        with self._lock:
            self._customers[customer.account_number] = customer

    def delete_account(self, account_number):
        self._maybe_fail("delete_account")
        with self._lock:
            if account_number not in self._customers:
                raise StorageError("Account ID not found")
            del self._customers[account_number]

    def apply_transaction(self, account_number, amount, transaction_type):
        self._maybe_fail("apply_transaction")
        with self._lock:
            target = self._customers.get(account_number)
            if target is None:
                return False, "Account ID not found", None
            if transaction_type == TRANSACTION_TYPES[0]:
                succeeded, message = target.deposit(amount)
            else:
                succeeded, message = target.withdraw(amount)
            return succeeded, message, target
