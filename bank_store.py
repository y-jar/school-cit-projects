"""
SimpleBankOrderly - File persistence and service module.
Version: 1.0

Three classes, layered so the GUI never touches file I/O directly:
    AccountStore   -> reads/writes accounts.txt (one record per line)
    TransactionLog -> appends audit entries to transactions.txt
    BankService    -> orchestration the GUI calls: account creation,
                      transaction processing, lookup, and history.

File layouts (PDS section 13):
    accounts.txt:     account_number,lastname,firstname,middlename,current_balance
    transactions.txt: account_number,amount,type,current_balance,timestamp
"""

__version__ = "1.0"

import os
from datetime import datetime

from customer import (ACCOUNT_FILE_NAME, LOG_FILE_NAME, STARTING_ACCOUNT_NUMBER,
                      Customer, DEFAULT_ACCOUNT_TYPE, is_valid_name,
                      parse_positive_amount)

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
                    current_balance=float(record_fields[4]),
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
        updated_lines = []
        with open(self.account_file_path, "r", encoding="utf-8") as account_file:
            for record_line in account_file:
                record_fields = record_line.strip().split(",")
                if record_fields and record_fields[0] == str(account_number):
                    updated_lines.append(
                        f"{account_number},{record_fields[1]},{record_fields[2]},"
                        f"{record_fields[3]},{round(float(new_balance), 2):.2f}\n")
                else:
                    updated_lines.append(record_line)
        with open(self.account_file_path, "w", encoding="utf-8") as account_file:
            account_file.writelines(updated_lines)


class TransactionLog:
    """Appends and reads audit entries in transactions.txt."""

    def __init__(self, log_file_path=LOG_FILE_NAME):
        self.log_file_path = log_file_path

    def ensure_file_exists(self):
        """Startup behavior (PDS section 12): create the file when missing."""
        if not os.path.exists(self.log_file_path):
            open(self.log_file_path, "w", encoding="utf-8").close()

    def append_entry(self, account_number, amount, transaction_type, current_balance):
        """Append one entry: account_number,amount,type,current_balance,timestamp."""
        timestamp_text = datetime.now().strftime(TIMESTAMP_FORMAT)
        log_entry = (f"{account_number},{round(float(amount), 2):.2f},"
                     f"{transaction_type},{round(float(current_balance), 2):.2f},"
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

    def __init__(self, account_store=None, transaction_log=None):
        self.account_store = account_store or AccountStore()
        self.transaction_log = transaction_log or TransactionLog()
        self.startup()

    def startup(self):
        """PDS section 12: both files exist before anything else happens."""
        self.account_store.ensure_file_exists()
        self.transaction_log.ensure_file_exists()

    def create_account(self, first_name, middle_name, last_name,
                       initial_deposit_text, account_type=DEFAULT_ACCOUNT_TYPE):
        """Validate and write a new account (PDS section 9, Create branch).
        Returns (customer_or_None, message)."""
        if not (is_valid_name(first_name) and is_valid_name(middle_name)
                and is_valid_name(last_name)):
            return None, "First, Middle, and Last names are required (letters only)"
        initial_deposit, error_message = parse_positive_amount(initial_deposit_text)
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
        return new_customer, f"Account {new_account_number} created for {new_customer.full_name}"

    def process_transaction(self, account_number, transaction_type,
                            deposit_amount_text, withdrawal_amount_text):
        """Apply ONE deposit or withdrawal (PDS section 9, Update branch).
        Returns (success: bool, message: str, customer_or_None)."""
        customer = self.lookup_account(account_number)
        if customer is None:
            return False, "Account ID not found", None

        deposit_text = (deposit_amount_text or "").strip()
        withdrawal_text = (withdrawal_amount_text or "").strip()

        # Mutual exclusion: a deposit and a withdrawal may never run together.
        if deposit_text and withdrawal_text:
            return False, "Cannot process a deposit and withdrawal at the same time", customer
        if transaction_type not in ("Deposit", "Withdrawal"):
            return False, "Select Deposit or Withdrawal first", customer

        selected_amount_text = deposit_text if transaction_type == "Deposit" else withdrawal_text
        if not selected_amount_text:
            self._log_invalid_attempt(customer)
            return False, "Enter an amount before updating", customer

        transaction_amount, error_message = parse_positive_amount(selected_amount_text)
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
        return succeeded, message, customer

    def lookup_account(self, account_number):
        """Find one account; non-numeric IDs simply miss instead of crashing."""
        try:
            numeric_account_number = int(str(account_number).strip())
        except ValueError:
            return None
        return self.account_store.find_account(numeric_account_number)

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
