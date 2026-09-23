"""
SimpleBankOrderly - File persistence and service module.
Version: 1.4.0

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

File layouts (PDS section 13):
    accounts.txt:     account_number,lastname,firstname,middlename,current_balance
    transactions.txt: account_number,amount,type,current_balance,timestamp
"""

__version__ = "1.4.0"

import os
from datetime import datetime
from decimal import Decimal

from customer import (ACCOUNT_FILE_NAME, LOG_FILE_NAME, MAX_TRANSACTION_AMOUNT,
                      STARTING_ACCOUNT_NUMBER, TRANSACTION_TYPES, Customer,
                      DEFAULT_ACCOUNT_TYPE, as_money, describe_reporting,
                      is_valid_name, is_valid_optional_name, parse_positive_amount)

# NOTABLE: shared timestamp format - the log file and the GUI history line
# both use it, and tests parse it back out of the files.
TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"


class AccountStore:
    """All reading and writing of accounts.txt."""

    def __init__(self, account_file_path=ACCOUNT_FILE_NAME):
        self.account_file_path = account_file_path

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
                if len(record_fields) != 5:
                    continue  # skip blank/malformed lines instead of crashing
                # record layout: account_number,lastname,firstname,middlename,balance
                customers.append(Customer(
                    first_name=record_fields[2],
                    middle_name=record_fields[3],
                    last_name=record_fields[1],
                    account_number=int(record_fields[0]),
                    current_balance=Decimal(record_fields[4]),
                ))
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

    def add_account(self, customer):
        """Append one new record line to accounts.txt."""
        account_record = (f"{customer.account_number},{customer.last_name},"
                          f"{customer.first_name},{customer.middle_name},"
                          f"{customer.current_balance:.2f}\n")
        with open(self.account_file_path, "a", encoding="utf-8") as account_file:
            account_file.write(account_record)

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
                        f"{record_fields[3]},{quantized_balance:.2f}\n")
                else:
                    updated_lines.append(record_line)
        with open(self.account_file_path, "w", encoding="utf-8") as account_file:
            account_file.writelines(updated_lines)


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
                 clock=datetime.now):
        self.account_store = account_store or AccountStore()
        self.transaction_log = transaction_log or TransactionLog(clock=clock)
        self.startup()

    def startup(self):
        """PDS section 12: both files exist before anything else happens."""
        self.account_store.ensure_file_exists()
        self.transaction_log.ensure_file_exists()

    def create_account(self, first_name, middle_name, last_name,
                       initial_deposit_text, account_type=DEFAULT_ACCOUNT_TYPE):
        """Validate and write a new account (PDS section 9, Create branch).
        Returns (customer_or_None, message)."""
        # v1.3: middle name is optional (PDS deviation) - first and last stay
        # required; a provided middle must still be letters only.
        if not (is_valid_name(first_name) and is_valid_name(last_name)):
            return None, "First and Last names are required (letters only)"
        if not is_valid_optional_name(middle_name):
            return None, "Middle name is optional but must be letters only"
        # v1.4.0: the initial deposit obeys the same single-amount ceiling
        # as any later transaction.
        initial_deposit, error_message = parse_positive_amount(
            initial_deposit_text, maximum=MAX_TRANSACTION_AMOUNT)
        if error_message:
            return None, error_message
        new_account_number = self.account_store.next_account_number()
        new_customer = Customer(first_name.strip(), middle_name.strip(),
                                last_name.strip(), new_account_number,
                                initial_deposit, account_type)
        self.account_store.add_account(new_customer)
        # The initial deposit is also the account's first logged transaction.
        self.transaction_log.append_entry(new_account_number, initial_deposit,
                                          "Deposit", initial_deposit)
        created_message = (f"Account {new_account_number} created for "
                           f"{new_customer.full_name}")
        return new_customer, created_message + describe_reporting(initial_deposit)

    def process_transaction(self, account_number, transaction_type, amount_text):
        """Apply ONE deposit or withdrawal from a single amount field
        (PDS section 9, Update branch; v1.1 single-field signature).
        Returns (success: bool, message: str, customer_or_None)."""
        customer = self.lookup_account(account_number)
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

        if transaction_type == "Deposit":
            succeeded, message = customer.deposit(transaction_amount)
        else:
            succeeded, message = customer.withdraw(transaction_amount)

        if succeeded:
            self.account_store.update_balance(customer.account_number,
                                              customer.current_balance)
            self.transaction_log.append_entry(customer.account_number,
                                              transaction_amount, transaction_type,
                                              customer.current_balance)
            # v1.4.0: a $10,000 transaction triggers the CTR reporting note.
            message += describe_reporting(transaction_amount)
        return succeeded, message, customer

    def lookup_account(self, account_number):
        """Find one account; non-numeric IDs simply miss instead of crashing."""
        try:
            numeric_account_number = int(str(account_number).strip())
        except ValueError:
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
        ranked_matches = []
        for customer in self.account_store.read_all_accounts():
            match_score = self._score_customer_match(customer, query_text)
            if match_score > 0:
                ranked_matches.append((customer, match_score))
        ranked_matches.sort(key=lambda match: (-match[1], match[0].account_number))
        return ranked_matches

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
