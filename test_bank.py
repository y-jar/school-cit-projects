"""
SimpleBankOrderly - Automated test runner for the PDS section 15 test plan.
Version: 1.0

Replicates every PDS test case (1 through 7.5) against the headless logic
layers (Customer, AccountStore, TransactionLog, BankService, and the pure
form helpers in bank_gui), plus extra "try to break it" cases the professor
asked for. GUI cosmetics are not coverable here - see results.md notes.

Run from the wk4 project folder:  python3 test_bank.py
The runner resets accounts.txt and transactions.txt first so the account
numbers in the expected results (1000, 1001) are reproducible.
"""

__version__ = "1.0"

import os
import sys
from datetime import datetime

from bank_gui import (FORM_FIELD_NAMES, clear_transaction_fields,
                      new_blank_form, reset_form_fields)
from bank_store import BankService
from customer import ACCOUNT_FILE_NAME, LOG_FILE_NAME


def read_file_lines(file_path):
    """Non-blank lines of a data file, newline-stripped."""
    with open(file_path, "r", encoding="utf-8") as data_file:
        return [line.rstrip("\n") for line in data_file if line.strip()]


def stored_balance(account_number):
    """Current balance for an account as written in accounts.txt."""
    for record_line in read_file_lines(ACCOUNT_FILE_NAME):
        record_fields = record_line.split(",")
        if record_fields[0] == str(account_number):
            return float(record_fields[4])
    return None


def last_log_entry():
    """Most recent transactions.txt entry, or empty string."""
    log_lines = read_file_lines(LOG_FILE_NAME)
    return log_lines[-1] if log_lines else ""


# ------------------------- PDS section 15 test cases -------------------------
def test_1_create_account_john(service):
    """Test 1: Create account (John, A, Doe, +$500) -> ID 1000 on file."""
    new_customer, result_message = service.create_account("John", "A", "Doe", "500")
    account_records = read_file_lines(ACCOUNT_FILE_NAME)
    passed = (new_customer is not None
              and new_customer.account_number == 1000
              and account_records == ["1000,Doe,John,A,500.00"])
    return passed, f"{result_message}; accounts.txt -> {account_records}"


def test_2_nonnumeric_deposit(service):
    """Test 2: 'abc' in deposit field -> error + transaction blocked."""
    succeeded, result_message, _ = service.process_transaction(1000, "Deposit", "abc", "")
    passed = (not succeeded and "numeric" in result_message.lower()
              and stored_balance(1000) == 500.00)
    return passed, (f"Rejected: '{result_message}'; balance stayed "
                    f"{stored_balance(1000):.2f}; log -> {last_log_entry()}")


def test_3_negative_withdrawal(service):
    """Test 3: -$50 withdrawal -> error + transaction blocked."""
    succeeded, result_message, _ = service.process_transaction(1000, "Withdrawal", "", "-50")
    passed = (not succeeded and "greater than zero" in result_message.lower()
              and stored_balance(1000) == 500.00)
    return passed, (f"Rejected: '{result_message}'; balance stayed "
                    f"{stored_balance(1000):.2f}")


def test_4_deposit_100(service):
    """Test 4: Deposit $100 into account 1000 -> balance rises to $600."""
    succeeded, result_message, updated_customer = service.process_transaction(
        1000, "Deposit", "100", "")
    passed = (succeeded and updated_customer.current_balance == 600.00
              and stored_balance(1000) == 600.00
              and last_log_entry().split(",")[:4] == ["1000", "100.00", "Deposit", "600.00"])
    return passed, (f"{result_message}; file balance {stored_balance(1000):.2f}; "
                    f"log -> {last_log_entry()}")


def test_5_overdraft(service):
    """Test 5: Withdraw $1000 from account 1000 (balance $600) -> blocked."""
    succeeded, result_message, _ = service.process_transaction(1000, "Withdrawal", "", "1000")
    passed = (not succeeded and "insufficient" in result_message.lower()
              and stored_balance(1000) == 600.00)
    return passed, f"Rejected: '{result_message}'; balance stayed {stored_balance(1000):.2f}"


def test_6_clear_button():
    """Test 6: Clear button with '50' in deposit field -> deposit field blank."""
    filled_form = dict(new_blank_form(),
                       first_name="John", account_number="1000", deposit_amount="50")
    cleared_form = clear_transaction_fields(filled_form)
    passed = (cleared_form["deposit_amount"] == ""
              and cleared_form["withdrawal_amount"] == ""
              and cleared_form["first_name"] == "John")  # Clear leaves other fields alone
    return passed, f"deposit_amount after Clear -> '{cleared_form['deposit_amount']}'"


def test_6_5_create_account_park(service):
    """Test 6.5: Create account (park, h, j, +$100) -> created with $100."""
    new_customer, result_message = service.create_account("park", "h", "j", "100")
    account_records = read_file_lines(ACCOUNT_FILE_NAME)
    passed = (new_customer is not None
              and new_customer.account_number == 1001
              and new_customer.current_balance == 100.00
              and account_records[-1] == "1001,j,park,h,100.00")
    return passed, f"{result_message}; last record -> {account_records[-1]}"


def test_7_reset_button():
    """Test 7: Reset button -> every form field blank for the next customer."""
    filled_form = {"first_name": "park", "middle_name": "h", "last_name": "j",
                   "account_number": "1001", "current_balance": "100.00",
                   "transaction_type": "Deposit", "deposit_amount": "2000",
                   "withdrawal_amount": ""}
    reset_form = reset_form_fields(filled_form)
    passed = all(reset_form[field_name] == "" for field_name in FORM_FIELD_NAMES)
    return passed, f"fields after Reset -> {reset_form}"


def test_7_5_deposit_after_reset(service):
    """Test 7.5: After reset, deposit $2000 into account 1001 -> processes normally."""
    succeeded, result_message, updated_customer = service.process_transaction(
        1001, "Deposit", "2000", "")
    passed = (succeeded and updated_customer.current_balance == 2100.00
              and stored_balance(1001) == 2100.00
              and last_log_entry().split(",")[:4] == ["1001", "2000.00", "Deposit", "2100.00"])
    return passed, (f"{result_message}; file balance {stored_balance(1001):.2f}; "
                    f"log -> {last_log_entry()}")


# ------------------------- Extra "try to break it" cases -------------------------
def test_8_simultaneous_deposit_and_withdrawal(service):
    """Extra: both amount boxes filled -> blocked (no simultaneous transactions)."""
    succeeded, result_message, _ = service.process_transaction(1000, "Deposit", "10", "20")
    passed = (not succeeded and "same time" in result_message.lower()
              and stored_balance(1000) == 600.00)
    return passed, f"Rejected: '{result_message}'"


def test_9_invalid_name_on_creation(service):
    """Extra: name 'J0hn' contains digits -> account creation blocked."""
    rejected_customer, result_message = service.create_account("J0hn", "A", "Doe", "50")
    record_count = len(read_file_lines(ACCOUNT_FILE_NAME))
    passed = (rejected_customer is None and "names" in result_message.lower()
              and record_count == 2)  # still only accounts 1000 and 1001
    return passed, f"Rejected: '{result_message}'; records on file -> {record_count}"


def test_10_unknown_account(service):
    """Extra: transaction on account 9999 -> Account ID not found."""
    succeeded, result_message, found_customer = service.process_transaction(
        9999, "Deposit", "10", "")
    passed = (not succeeded and result_message == "Account ID not found"
              and found_customer is None)
    return passed, f"Rejected: '{result_message}'"


def test_11_zero_deposit(service):
    """Extra: $0 deposit -> blocked (only positive values allowed)."""
    succeeded, result_message, _ = service.process_transaction(1000, "Deposit", "0", "")
    passed = (not succeeded and "greater than zero" in result_message.lower()
              and stored_balance(1000) == 600.00)
    return passed, f"Rejected: '{result_message}'"


def main():
    """Fresh slate, run every case in PDS order, print the results table."""
    for data_file_path in (ACCOUNT_FILE_NAME, LOG_FILE_NAME):
        if os.path.exists(data_file_path):
            os.remove(data_file_path)
    service = BankService()  # startup() recreates both files (PDS section 12)

    test_suite = [
        ("1", "Create account (John, A, Doe, +$500 initial)",
         "Recorded in accounts.txt with ID 1000", test_1_create_account_john),
        ("2", "Enter 'abc' in deposit field",
         "Error message + transaction blocked", test_2_nonnumeric_deposit),
        ("3", "Enter -$50 in withdrawal field",
         "Error message + transaction blocked", test_3_negative_withdrawal),
        ("4", "Deposit $100 into account 1000",
         "Balance reflects +$100 (600.00)", test_4_deposit_100),
        ("5", "Withdraw $1000 from account 1000 (balance $600)",
         "Insufficient funds, balance unchanged", test_5_overdraft),
        ("6", "Clear button with 50 in deposit field",
         "Deposit field cleared, other fields kept", test_6_clear_button),
        ("6.5", "Create account (park, h, j, +$100 initial)",
         "Account created, balance 100.00", test_6_5_create_account_park),
        ("7", "Reset button with full form",
         "All fields blank for a new customer", test_7_reset_button),
        ("7.5", "After reset, deposit $2000 into account 1001",
         "Processed normally, balance 2100.00", test_7_5_deposit_after_reset),
        ("8", "Extra: fill BOTH deposit and withdrawal boxes",
         "Blocked - no simultaneous deposit/withdrawal", test_8_simultaneous_deposit_and_withdrawal),
        ("9", "Extra: create account with name 'J0hn'",
         "Blocked - letters only in name fields", test_9_invalid_name_on_creation),
        ("10", "Extra: transaction on account 9999",
         "Blocked - Account ID not found", test_10_unknown_account),
        ("11", "Extra: $0 deposit",
         "Blocked - amount must be greater than zero", test_11_zero_deposit),
    ]

    run_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("=" * 72)
    print(f"SimpleBankOrderly automated test run (PDS section 15) - v{__version__}")
    print(f"Run: {run_timestamp} | Fresh slate: accounts.txt and transactions.txt reset")
    print("=" * 72)
    print(f"| {'Test':<5} | {'Action':<44} | {'Result':<6} |")
    print(f"|{'-' * 7}|{'-' * 46}|{'-' * 8}|")

    passed_count = 0
    for test_number, test_action, expected_text, test_function in test_suite:
        if test_function.__code__.co_argcount > 0:
            test_passed, actual_summary = test_function(service)
        else:
            test_passed, actual_summary = test_function()
        passed_count += int(test_passed)
        result_marker = "PASS" if test_passed else "FAIL"
        print(f"| {test_number:<5} | {test_action:<44} | {result_marker:<6} |")
        print(f"|       |   expected: {expected_text}")
        print(f"|       |   actual:   {actual_summary}")

    print("=" * 72)
    print(f"SUMMARY: {passed_count}/{len(test_suite)} tests passed")
    return 0 if passed_count == len(test_suite) else 1


if __name__ == "__main__":
    sys.exit(main())
