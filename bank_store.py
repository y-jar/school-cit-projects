"""
SimpleBankOrderly - File persistence and service module.
Version: 1.8.0

Three classes, layered so the GUI never touches file I/O directly:
    AccountStore   -> reads/writes accounts.txt (one record per line)
    TransactionLog -> appends audit entries to transactions.txt
    BankService    -> orchestration the GUI calls: account creation,
                      transaction processing, lookup, ranked search,
                      and history.

v1.1 changes:
    - money is decimal.Decimal end to end (balances read back as Decimal)
    - process_transaction takes ONE amount text (the GUI now has a single
      Amount field, so a simultaneous deposit+withdrawal is impossible
      by design instead of by validation)
    - new search_accounts(): ranked Account-ID-or-name matching that the
      Customer Lookup popup displays best-match-first

v1.3 change: middle name is optional in create_account (deliberate PDS
section 8 deviation) - first and last stay required, a provided middle
must still be letters only, and the file record keeps its 5-field layout
with an empty middlename field when blank.

v1.3.1 change (logic-audit fix): the transaction type check uses the
shared TRANSACTION_TYPES constant from customer.py - the GUI's radio row
is built from the same tuple, so the accepted set lives in exactly one
place.

v1.4.0 changes (test-driven design - whole-project testability pass):
    - the clock is now an INJECTED dependency (TransactionLog and
      BankService both take `clock=datetime.now`), so timestamps in
      transactions.txt are deterministic under test instead of hidden
      calls to datetime.now() deep in append_entry.
    - create_account and process_transaction enforce
      MAX_TRANSACTION_AMOUNT and append the CTR note from
      customer.describe_reporting() when an amount hits $10,000.
    - constructors no longer touch the working directory when a test
      supplies its own AccountStore/TransactionLog (tmp_path fixtures).

v1.5.0 change (week 6 - MySQL integration):
    - create_account takes an optional `address` (defaults to
      customer.DEFAULT_ADDRESS). The value rides on the Customer object, so
      the service is storage-agnostic: the same call works whether the store
      is the file-backed AccountStore or the MySQL MySqlAccountStore.
    - AccountStore's file layout gained the address so the fallback persists
      every field (see v1.6.0).

v1.6.0 changes (week 6 follow-up - address editing and smarter lookup):
    - AccountStore now writes a 6-field record INCLUDING the address, so the
      file fallback stores all customer fields and update_account works
      identically against the file store and MySQL.
    - AccountStore.update_account() and BankService.update_account() persist
      edited names + address for a loaded account (no transaction-log entry -
      an identity edit is not a money movement).
    - BankService.list_accounts_alphabetically() (last, then first, then
      account number) and the pure filter_accounts() helper back the new
      auto-loading, filterable Customer Lookup. The existing ranked
      search_accounts() is unchanged and still available.

v1.8.0 changes (testing-audit hardening):
    - AccountStore gets a threading.Lock and an atomic apply_transaction()
      (read-modify-write under the lock), matching the MySQL store so the
      service has one locked write path on both backends.
    - read_all_accounts skips malformed 6-field lines instead of raising
      ValueError out of a lookup.
    - BankService catches StorageError from any store call and returns a
      graceful message/neutral instead of letting a database outage crash a
      GUI callback. process_transaction delegates to store.apply_transaction
      when available.

File layouts (PDS section 13):
    accounts.txt:     account_number,lastname,firstname,middlename,address,current_balance
    transactions.txt: account_number,amount,type,current_balance,timestamp
    customers (MySQL): account_number,last_name,first_name,middle_name,address,balance
"""

__version__ = "1.8.0"

import os
import threading
from datetime import datetime
from decimal import Decimal, InvalidOperation

from customer import (ACCOUNT_FILE_NAME, LOG_FILE_NAME,
                      BALANCE_SNAPSHOT_FILE_NAME, MAX_TRANSACTION_AMOUNT,
                      STARTING_ACCOUNT_NUMBER, TRANSACTION_TYPES, Customer,
                      DEFAULT_ACCOUNT_TYPE, DEFAULT_ADDRESS,
                      DELETE_TRANSACTION_TYPE, as_money,
                      describe_reporting, is_valid_name, is_valid_name_length,
                      is_valid_optional_address, is_valid_optional_name,
                      parse_positive_amount)
from balance_snapshot import export_balance_snapshot
from storage_errors import StorageError

# NOTABLE (v1.8.0): the single message shown whenever storage is unreachable, so
# every layer (service, controller, tests) agrees on the wording.
STORAGE_ERROR_MESSAGE = "Database unavailable - please try again"

# NOTABLE: shared timestamp format - the log file and the GUI history line
# both use it, and tests parse it back out of the files.
TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"


class AccountStore:
    """All reading and writing of accounts.txt.

    v1.6.0: the file record gained the address field so the file fallback
    stores ALL customer fields (matching the MySQL columns). Layout:
        account_number,lastname,firstname,middlename,address,current_balance
    """

    def __init__(self, account_file_path=ACCOUNT_FILE_NAME):
        self.account_file_path = account_file_path
        # NOTABLE (v1.8.0): guards the read-modify-write in apply_transaction so
        # two threads cannot interleave and lose a balance update.
        self._lock = threading.RLock()

    def ensure_file_exists(self):
        """Startup behavior (PDS section 12): create the file when missing."""
        if not os.path.exists(self.account_file_path):
            open(self.account_file_path, "w", encoding="utf-8").close()

    def read_all_accounts(self):
        """Return every record as a Customer, in file order. Blank lines ignored."""
        customers = []
        with open(self.account_file_path, "r", encoding="utf-8") as account_file:
            for record_line in account_file:
                record_fields = record_line.strip().split(",")
                if len(record_fields) != 6:
                    continue  # skip blank/malformed lines instead of crashing
                # layout: number,lastname,firstname,middlename,address,balance
                # NOTABLE (v1.8.0): a corrupted field (non-numeric id or balance)
                # is skipped instead of raising ValueError out of a lookup.
                try:
                    customers.append(Customer(
                        first_name=record_fields[2],
                        middle_name=record_fields[3],
                        last_name=record_fields[1],
                        account_number=int(record_fields[0]),
                        current_balance=Decimal(record_fields[5]),
                        address=record_fields[4],
                    ))
                except (ValueError, InvalidOperation):
                    continue
        return customers

    def find_account(self, account_number):
        """Return the Customer for an account number, or None when absent."""
        for customer in self.read_all_accounts():
            if customer.account_number == account_number:
                return customer
        return None

    # NOTABLE: next ID comes from the LAST line of the file (professor's rule),
    # falling back to STARTING_ACCOUNT_NUMBER on an empty file.
    def next_account_number(self):
        all_customers = self.read_all_accounts()
        if not all_customers:
            return STARTING_ACCOUNT_NUMBER
        return all_customers[-1].account_number + 1

    @staticmethod
    def _format_record(customer):
        """One 6-field account line (the single place the file layout lives)."""
        return (f"{customer.account_number},{customer.last_name},"
                f"{customer.first_name},{customer.middle_name},"
                f"{customer.address},{customer.current_balance:.2f}\n")

    def add_account(self, customer):
        """Append one new record line to accounts.txt."""
        with open(self.account_file_path, "a", encoding="utf-8") as account_file:
            account_file.write(self._format_record(customer))

    def update_balance(self, account_number, new_balance):
        """Rewrite accounts.txt with one balance changed; record order preserved."""
        quantized_balance = as_money(new_balance)
        updated_lines = []
        with open(self.account_file_path, "r", encoding="utf-8") as account_file:
            for record_line in account_file:
                record_fields = record_line.strip().split(",")
                if record_fields and record_fields[0] == str(account_number):
                    updated_lines.append(
                        f"{account_number},{record_fields[1]},{record_fields[2]},"
                        f"{record_fields[3]},{record_fields[4]},{quantized_balance:.2f}\n")
                else:
                    updated_lines.append(record_line)
        with open(self.account_file_path, "w", encoding="utf-8") as account_file:
            account_file.writelines(updated_lines)

    def update_account(self, customer):
        """Rewrite one account's identity fields; balance and order preserved.

        v1.6.0: the file fallback now persists address too, so an
        Update Account works identically against the file store and MySQL.
        """
        updated_lines = []
        with open(self.account_file_path, "r", encoding="utf-8") as account_file:
            for record_line in account_file:
                record_fields = record_line.strip().split(",")
                if record_fields and record_fields[0] == str(customer.account_number):
                    updated_lines.append(self._format_record(customer))
                else:
                    updated_lines.append(record_line)
        with open(self.account_file_path, "w", encoding="utf-8") as account_file:
            account_file.writelines(updated_lines)

    def delete_account(self, account_number):
        """Remove one account and rewrite accounts.txt (order preserved).

        v1.9.0: raises StorageError when the account number is absent, so the
        service turns it into a graceful message like any other store failure.
        """
        with self._lock:
            all_customers = self.read_all_accounts()
            remaining_customers = [customer for customer in all_customers
                                   if customer.account_number != account_number]
            if len(remaining_customers) == len(all_customers):
                raise StorageError("Account ID not found")
            self._write_all_accounts(remaining_customers)

    def _write_all_accounts(self, customers):
        """Rewrite the whole file from a customer list (used under the lock)."""
        with open(self.account_file_path, "w", encoding="utf-8") as account_file:
            for customer in customers:
                account_file.write(self._format_record(customer))

    def apply_transaction(self, account_number, amount, transaction_type):
        """Atomic read-modify-write of one balance under the file lock.

        v1.8.0: mirrors MySqlAccountStore.apply_transaction so BankService has
        one locked write path on both backends. Returns
        (succeeded: bool, message: str, customer_or_None).
        """
        with self._lock:
            all_customers = self.read_all_accounts()
            target_customer = next(
                (customer for customer in all_customers
                 if customer.account_number == account_number), None)
            if target_customer is None:
                return False, "Account ID not found", None
            if transaction_type == TRANSACTION_TYPES[0]:      # "Deposit"
                succeeded, message = target_customer.deposit(amount)
            else:
                succeeded, message = target_customer.withdraw(amount)
            if not succeeded:
                return False, message, target_customer
            self._write_all_accounts(all_customers)
            return True, message, target_customer


class TransactionLog:
    """Appends and reads audit entries in transactions.txt."""

    # NOTABLE (v1.4.0): `clock` is injected (defaults to datetime.now) so
    # tests can freeze time and assert the exact timestamp written to file.
    def __init__(self, log_file_path=LOG_FILE_NAME, clock=datetime.now):
        self.log_file_path = log_file_path
        self.clock = clock

    def ensure_file_exists(self):
        """Startup behavior (PDS section 12): create the file when missing."""
        if not os.path.exists(self.log_file_path):
            open(self.log_file_path, "w", encoding="utf-8").close()

    def append_entry(self, account_number, amount, transaction_type, current_balance):
        """Append one entry: account_number,amount,type,current_balance,timestamp."""
        timestamp_text = self.clock().strftime(TIMESTAMP_FORMAT)
        log_entry = (f"{account_number},{as_money(amount):.2f},"
                     f"{transaction_type},{as_money(current_balance):.2f},"
                     f"{timestamp_text}\n")
        with open(self.log_file_path, "a", encoding="utf-8") as log_file:
            log_file.write(log_entry)

    def read_entries(self, account_number=None):
        """Return entry lines newest-last; optionally filtered to one account."""
        with open(self.log_file_path, "r", encoding="utf-8") as log_file:
            entry_lines = [line.rstrip("\n") for line in log_file if line.strip()]
        if account_number is None:
            return entry_lines
        return [line for line in entry_lines
                if line.split(",")[0] == str(account_number)]


class BankService:
    """Orchestration layer the GUI talks to. Encodes PDS sections 8 and 9
    so the GUI stays free of business rules."""

    # NOTABLE (v1.4.0): the injected clock flows into the default
    # TransactionLog so a test that passes only a clock still gets
    # deterministic log timestamps. A caller-supplied transaction_log
    # wins, so fully-wired tests can pass both.
    def __init__(self, account_store=None, transaction_log=None,
                 clock=datetime.now, snapshot_path=BALANCE_SNAPSHOT_FILE_NAME):
        self.account_store = account_store or AccountStore()
        self.transaction_log = transaction_log or TransactionLog(clock=clock)
        self.clock = clock
        self.snapshot_path = snapshot_path
        self.startup()

    def startup(self):
        """PDS section 12: both files exist before anything else happens."""
        self.account_store.ensure_file_exists()
        self.transaction_log.ensure_file_exists()

    def _refresh_balance_snapshot(self):
        """Best-effort recovery snapshot after a successful write.

        v1.9.0: writes balances.txt so the last known balances survive a later
        MySQL outage. Storage/IO errors are swallowed so a snapshot problem can
        never turn a successful write into a failure.
        """
        try:
            export_balance_snapshot(self.account_store, self.snapshot_path,
                                    self.clock)
        except (StorageError, OSError):
            pass

    def create_account(self, first_name, middle_name, last_name,
                       initial_deposit_text, account_type=DEFAULT_ACCOUNT_TYPE,
                       address=DEFAULT_ADDRESS):
        """Validate and write a new account (PDS section 9, Create branch).
        Returns (customer_or_None, message)."""
        # v1.3: middle name is optional (PDS deviation) - first and last stay
        # required; a provided middle must still be letters only.
        if not (is_valid_name(first_name) and is_valid_name(last_name)):
            return None, "First and Last names are required (letters only)"
        if not is_valid_optional_name(middle_name):
            return None, "Middle name is optional but must be letters only"
        # v1.8.0: names must also fit the VARCHAR(64) columns.
        if not (is_valid_name_length(first_name) and is_valid_name_length(last_name)
                and is_valid_name_length(middle_name)):
            return None, "Name must be 64 characters or fewer"
        # v1.5.0: the address is optional (blank keeps DEFAULT_ADDRESS) but must
        # fit the database column so it is never silently truncated.
        if not is_valid_optional_address(address):
            return None, "Address must be 255 characters or fewer"
        # v1.4.0: the initial deposit obeys the same single-amount ceiling
        # as any later transaction.
        initial_deposit, error_message = parse_positive_amount(
            initial_deposit_text, maximum=MAX_TRANSACTION_AMOUNT)
        if error_message:
            return None, error_message
        # v1.8.0: any storage outage becomes a graceful message, not a crash.
        try:
            new_account_number = self.account_store.next_account_number()
            new_customer = Customer(first_name.strip(), middle_name.strip(),
                                    last_name.strip(), new_account_number,
                                    initial_deposit, account_type, address)
            self.account_store.add_account(new_customer)
        except StorageError:
            return None, STORAGE_ERROR_MESSAGE
        # The initial deposit is also the account's first logged transaction.
        self.transaction_log.append_entry(new_account_number, initial_deposit,
                                          "Deposit", initial_deposit)
        self._refresh_balance_snapshot()
        created_message = (f"Account {new_account_number} created for "
                           f"{new_customer.full_name}")
        return new_customer, created_message + describe_reporting(initial_deposit)

    def update_account(self, account_number, first_name, middle_name, last_name,
                       address):
        """Persist edited identity fields (names + address) for one account.

        v1.6.0: the "Update Account" path. Reuses the exact validators from
        create_account so an edit can never store something a create would
        reject. Balance and account type are preserved, and NO transaction-log
        entry is written - editing a name/address is not a money movement.
        Returns (success: bool, message: str, customer_or_None).
        """
        try:
            existing_customer = self.lookup_account(account_number)
        except StorageError:
            return False, STORAGE_ERROR_MESSAGE, None
        if existing_customer is None:
            return False, "Account ID not found", None
        if not (is_valid_name(first_name) and is_valid_name(last_name)):
            return False, "First and Last names are required (letters only)", existing_customer
        if not is_valid_optional_name(middle_name):
            return False, "Middle name is optional but must be letters only", existing_customer
        if not (is_valid_name_length(first_name) and is_valid_name_length(last_name)
                and is_valid_name_length(middle_name)):
            return False, "Name must be 64 characters or fewer", existing_customer
        if not is_valid_optional_address(address):
            return False, "Address must be 255 characters or fewer", existing_customer
        updated_customer = Customer(first_name.strip(), middle_name.strip(),
                                    last_name.strip(), account_number,
                                    existing_customer.current_balance,
                                    existing_customer.account_type, address)
        try:
            self.account_store.update_account(updated_customer)
        except StorageError:
            return False, STORAGE_ERROR_MESSAGE, existing_customer
        return (True,
                f"Account {account_number} updated for {updated_customer.full_name}",
                updated_customer)

    def delete_account(self, account_number):
        """Delete an account and record it in the audit log.

        v1.9.0: the balance is captured BEFORE the row is removed, so the log
        entry stores the account's final balance. Returns (success, message).
        """
        try:
            existing_customer = self.lookup_account(account_number)
        except StorageError:
            return False, STORAGE_ERROR_MESSAGE
        if existing_customer is None:
            return False, "Account ID not found"
        balance_before_deletion = existing_customer.current_balance
        try:
            self.account_store.delete_account(existing_customer.account_number)
        except StorageError:
            return False, STORAGE_ERROR_MESSAGE
        self.transaction_log.append_entry(
            existing_customer.account_number, balance_before_deletion,
            DELETE_TRANSACTION_TYPE, balance_before_deletion)
        self._refresh_balance_snapshot()
        return True, f"Account {existing_customer.account_number} deleted"

    def process_transaction(self, account_number, transaction_type, amount_text):
        """Apply ONE deposit or withdrawal from a single amount field
        (PDS section 9, Update branch; v1.1 single-field signature).
        Returns (success: bool, message: str, customer_or_None)."""
        try:
            customer = self.lookup_account(account_number)
        except StorageError:
            return False, STORAGE_ERROR_MESSAGE, None
        if customer is None:
            return False, "Account ID not found", None
        if transaction_type not in TRANSACTION_TYPES:
            return False, "Select Deposit or Withdrawal first", customer

        selected_amount_text = (amount_text or "").strip()
        if not selected_amount_text:
            self._log_invalid_attempt(customer)
            return False, "Enter an amount before updating", customer

        # v1.4.0: same ceiling as account creation - an over-limit amount is
        # a validation failure, so it follows the invalid-attempt path.
        transaction_amount, error_message = parse_positive_amount(
            selected_amount_text, maximum=MAX_TRANSACTION_AMOUNT)
        if error_message:
            self._log_invalid_attempt(customer)
            return False, error_message, customer

        # NOTABLE (v1.8.0): when the store offers an atomic apply_transaction
        # (both the file and MySQL stores do), use it so the read-modify-write
        # is locked and concurrent withdrawals cannot lose an update.
        try:
            if hasattr(self.account_store, "apply_transaction"):
                succeeded, message, customer = self.account_store.apply_transaction(
                    customer.account_number, transaction_amount, transaction_type)
            else:
                if transaction_type == "Deposit":
                    succeeded, message = customer.deposit(transaction_amount)
                else:
                    succeeded, message = customer.withdraw(transaction_amount)
                if succeeded:
                    self.account_store.update_balance(customer.account_number,
                                                      customer.current_balance)
        except StorageError:
            return False, STORAGE_ERROR_MESSAGE, customer

        if succeeded:
            self.transaction_log.append_entry(customer.account_number,
                                              transaction_amount, transaction_type,
                                              customer.current_balance)
            self._refresh_balance_snapshot()
            # v1.4.0: a $10,000 transaction triggers the CTR reporting note.
            message += describe_reporting(transaction_amount)
        return succeeded, message, customer

    def lookup_account(self, account_number):
        """Find one account; non-numeric IDs simply miss instead of crashing.

        NOTABLE (v1.8.0): a StorageError from the backend is intentionally NOT
        swallowed here - write methods wrap this call and turn it into a
        graceful message, while the read-only search/list helpers return [].
        """
        try:
            numeric_account_number = int(str(account_number).strip())
        except (ValueError, TypeError):
            return None
        return self.account_store.find_account(numeric_account_number)

    def search_accounts(self, search_text):
        """Rank accounts by how well they match an Account ID or name query.

        NOTABLE: pure ranking logic (no GUI, no files written) so the lookup
        popup stays thin and the ranking is unit-testable headless.
        Returns [(customer, match_score)] best match first; equal scores
        fall back to lower account number first.
        """
        query_text = str(search_text).strip().lower()
        if not query_text:
            return []
        try:
            all_customers = self.account_store.read_all_accounts()
        except StorageError:
            return []  # a read outage yields no matches rather than a crash
        ranked_matches = []
        for customer in all_customers:
            match_score = self._score_customer_match(customer, query_text)
            if match_score > 0:
                ranked_matches.append((customer, match_score))
        ranked_matches.sort(key=lambda match: (-match[1], match[0].account_number))
        return ranked_matches

    # NOTABLE (v1.6.0): the Customer Lookup now auto-loads EVERY account in
    # alphabetical order and lets the user filter down. Sorting is by last name,
    # then first name, then account number (case-insensitive), so "Doe" sorts
    # before "Lee" regardless of capitalization.
    def list_accounts_alphabetically(self):
        """Every account sorted alphabetically (last, first, then number)."""
        try:
            all_customers = self.account_store.read_all_accounts()
        except StorageError:
            return []  # v1.8.0: a read outage shows an empty roster, no crash
        return sorted(all_customers,
                      key=lambda customer: (customer.last_name.lower(),
                                            customer.first_name.lower(),
                                            customer.account_number))

    # NOTABLE: match strength, strongest first - the lookup popup shows the
    # best match at the top and weaker guesses below ("top being best,
    # low being not likely").
    #   100 exact Account ID      90 exact full name      85 Account ID prefix
    #    80 exact last name       70 exact first name     60 exact middle name
    #    50 full name starts-with 40 full name contains
    #    30 name part starts-with 20 name part contains
    @staticmethod
    def _score_customer_match(customer, query_text):
        account_number_text = str(customer.account_number)
        if query_text == account_number_text:
            return 100
        full_name_text = customer.full_name.lower()
        name_parts = (customer.first_name.lower(),
                      customer.middle_name.lower(),
                      customer.last_name.lower())
        if query_text == full_name_text:
            return 90
        if account_number_text.startswith(query_text):
            return 85
        if query_text == name_parts[2]:
            return 80
        if query_text == name_parts[0]:
            return 70
        if query_text == name_parts[1]:
            return 60
        if full_name_text.startswith(query_text):
            return 50
        if query_text in full_name_text:
            return 40
        for name_part in name_parts:
            if name_part.startswith(query_text):
                return 30
        for name_part in name_parts:
            if query_text in name_part:
                return 20
        return 0

    def get_history(self, account_number=None):
        """Transaction log lines for one account (or all when None)."""
        if account_number is None:
            return self.transaction_log.read_entries()
        return self.transaction_log.read_entries(account_number)

    # NOTABLE: PDS section 9 logs invalid attempts with amount 0 so failed
    # input is still part of the audit trail.
    def _log_invalid_attempt(self, customer):
        self.transaction_log.append_entry(customer.account_number, 0,
                                          "Invalid Transaction",
                                          customer.current_balance)


# ------------------------- Pure lookup filtering (v1.6.0) -------------------------
def filter_accounts(customers, query_text):
    """Return the customers whose account number or full name contains the query.

    NOTABLE (v1.6.0): pure list-in/list-out helper, so the lookup dialog can
    cache the alphabetical roster once and filter it on every keystroke with no
    repeated database reads - and the filter logic is unit-testable headless.
    A blank query returns the whole list (the dialog's auto-loaded view). The
    incoming order is preserved, so the caller's alphabetical sort survives.
    """
    cleaned_query = str(query_text or "").strip().lower()
    if not cleaned_query:
        return list(customers)
    return [
        customer
        for customer in customers
        if cleaned_query in str(customer.account_number)
        or cleaned_query in customer.full_name.lower()
    ]
