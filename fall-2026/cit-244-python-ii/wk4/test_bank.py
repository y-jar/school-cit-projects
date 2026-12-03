"""
SimpleBankOrderly - Automated test runner for the PDS section 15 test plan.
Version: 1.3.1

Replicates every PDS test case (1 through 7.5) against the headless logic
layers (Customer, AccountStore, TransactionLog, BankService, and the pure
form helpers in bank_gui), plus extra "try to break it" cases the professor
asked for. GUI cosmetics are not coverable here - see results.md notes.

v1.2 changes:
    - FORM_FIELD_NAMES gains user_mode (reset test covers it automatically)
    - new test 15 checks resolve_widget_states: the pure rule set behind the
      Existing User / New Customer Status radios (New User greys the
      transaction section and unlocks inline creation; Existing reverses).

v1.3 change: middle name is optional (deliberate PDS section 8 deviation)
- new test 16 creates an account with a blank middle and confirms the
empty-field record, the collapsed full_name, and search; a middle with
digits is still rejected.

v1.3.1 changes (logic-audit break-it cases):
    - new test 17: "1e999" amount - v1.3 and earlier raised an uncaught
      InvalidOperation (quantize past the 28-digit decimal context);
      must now be a clean "too large" rejection, balance untouched, and
      an Invalid Transaction log entry.
    - new test 18: "0.001" amount - v1.3 and earlier let it parse then
      mislabeled the rejection; must now be "Minimum amount is $0.01",
      balance untouched, attempt logged.
    - run timestamp uses bank_store.TIMESTAMP_FORMAT (was a second
      hardcoded copy of the same literal).

Run from the wk4 project folder:  python3 test_bank.py
The runner resets accounts.txt and transactions.txt first so the account
numbers in the expected results (1000, 1001) are reproducible.
"""

__version__ = "1.3.1"

import os
import sys
from datetime import datetime
from decimal import Decimal

from bank_gui import (EXISTING_USER_MODE, FORM_FIELD_NAMES, NEW_USER_MODE,
                      clear_transaction_fields, new_blank_form,
                      reset_form_fields, resolve_widget_states)
from bank_store import BankService, TIMESTAMP_FORMAT
from customer import ACCOUNT_FILE_NAME, LOG_FILE_NAME


def read_file_lines(file_path):
    """Non-blank lines of a data file, newline-stripped."""
    with open(file_path, "r", encoding="utf-8") as data_file:
        return [line.rstrip("\n") for line in data_file if line.strip()]


def stored_balance(account_number):
    """Current balance for an account as written in accounts.txt (Decimal)."""
    for record_line in read_file_lines(ACCOUNT_FILE_NAME):
        record_fields = record_line.split(",")
        if record_fields[0] == str(account_number):
            return Decimal(record_fields[4])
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
    """Test 2: 'abc' in the amount field -> error + transaction blocked."""
    succeeded, result_message, _ = service.process_transaction(1000, "Deposit", "abc")
    passed = (not succeeded and "numeric" in result_message.lower()
              and stored_balance(1000) == Decimal("500.00"))
    return passed, (f"Rejected: '{result_message}'; balance stayed "
                    f"{stored_balance(1000):.2f}; log -> {last_log_entry()}")


def test_3_negative_withdrawal(service):
    """Test 3: -$50 withdrawal -> error + transaction blocked."""
    succeeded, result_message, _ = service.process_transaction(1000, "Withdrawal", "-50")
    passed = (not succeeded and "greater than zero" in result_message.lower()
              and stored_balance(1000) == Decimal("500.00"))
    return passed, (f"Rejected: '{result_message}'; balance stayed "
                    f"{stored_balance(1000):.2f}")


def test_4_deposit_100(service):
    """Test 4: Deposit $100 into account 1000 -> balance rises to $600."""
    succeeded, result_message, updated_customer = service.process_transaction(
        1000, "Deposit", "100")
    passed = (succeeded and updated_customer.current_balance == Decimal("600.00")
              and stored_balance(1000) == Decimal("600.00")
              and last_log_entry().split(",")[:4] == ["1000", "100.00", "Deposit", "600.00"])
    return passed, (f"{result_message}; file balance {stored_balance(1000):.2f}; "
                    f"log -> {last_log_entry()}")


def test_5_overdraft(service):
    """Test 5: Withdraw $1000 from account 1000 (balance $600) -> blocked."""
    succeeded, result_message, _ = service.process_transaction(1000, "Withdrawal", "1000")
    passed = (not succeeded and "insufficient" in result_message.lower()
              and stored_balance(1000) == Decimal("600.00"))
    return passed, f"Rejected: '{result_message}'; balance stayed {stored_balance(1000):.2f}"


def test_6_clear_button():
    """Test 6: Clear button with '50' in the amount field -> amount field blank."""
    filled_form = dict(new_blank_form(),
                       first_name="John", account_number="1000", transaction_amount="50")
    cleared_form = clear_transaction_fields(filled_form)
    passed = (cleared_form["transaction_amount"] == ""
              and cleared_form["first_name"] == "John")  # Clear leaves other fields alone
    return passed, f"transaction_amount after Clear -> '{cleared_form['transaction_amount']}'"


def test_6_5_create_account_park(service):
    """Test 6.5: Create account (park, h, j, +$100) -> created with $100."""
    new_customer, result_message = service.create_account("park", "h", "j", "100")
    account_records = read_file_lines(ACCOUNT_FILE_NAME)
    passed = (new_customer is not None
              and new_customer.account_number == 1001
              and new_customer.current_balance == Decimal("100.00")
              and account_records[-1] == "1001,j,park,h,100.00")
    return passed, f"{result_message}; last record -> {account_records[-1]}"


def test_7_reset_button():
    """Test 7: Reset button -> every form field blank for the next customer."""
    filled_form = {"user_mode": "New User",
                   "first_name": "park", "middle_name": "h", "last_name": "j",
                   "account_number": "1001", "current_balance": "100.00",
                   "transaction_type": "Deposit", "transaction_amount": "2000"}
    reset_form = reset_form_fields(filled_form)
    passed = all(reset_form[field_name] == "" for field_name in FORM_FIELD_NAMES)
    return passed, f"fields after Reset -> {reset_form}"


def test_7_5_deposit_after_reset(service):
    """Test 7.5: After reset, deposit $2000 into account 1001 -> processes normally."""
    succeeded, result_message, updated_customer = service.process_transaction(
        1001, "Deposit", "2000")
    passed = (succeeded and updated_customer.current_balance == Decimal("2100.00")
              and stored_balance(1001) == Decimal("2100.00")
              and last_log_entry().split(",")[:4] == ["1001", "2000.00", "Deposit", "2100.00"])
    return passed, (f"{result_message}; file balance {stored_balance(1001):.2f}; "
                    f"log -> {last_log_entry()}")


# ------------------------- Extra "try to break it" cases -------------------------
def test_8_decimal_precision(service):
    """Extra: $0.10 then $0.20 deposits land on EXACTLY $600.30 (Decimal, not float).

    NOTABLE: this is the v1.1 float->Decimal migration proof - with floats
    600 + 0.10 + 0.20 would drift to 600.3000000000001 and fail this test.
    """
    succeeded_first, _, _ = service.process_transaction(1000, "Deposit", "0.10")
    succeeded_second, result_message, _ = service.process_transaction(1000, "Deposit", "0.20")
    final_balance = stored_balance(1000)
    passed = (succeeded_first and succeeded_second
              and final_balance == Decimal("600.30")
              and read_file_lines(ACCOUNT_FILE_NAME)[0].endswith("600.30"))
    return passed, f"{result_message}; file balance -> {final_balance}"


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
        9999, "Deposit", "10")
    passed = (not succeeded and result_message == "Account ID not found"
              and found_customer is None)
    return passed, f"Rejected: '{result_message}'"


def test_11_zero_deposit(service):
    """Extra: $0 deposit -> blocked (only positive values allowed)."""
    succeeded, result_message, _ = service.process_transaction(1000, "Deposit", "0")
    passed = (not succeeded and "greater than zero" in result_message.lower()
              and stored_balance(1000) == Decimal("600.30"))
    return passed, f"Rejected: '{result_message}'"


# ------------------------- v1.1 search-ranking cases (Customer Lookup popup) -------------------------
def test_12_search_by_last_name(service):
    """Extra: 'Doe' search -> account 1000 ranked first (exact last name)."""
    ranked_matches = service.search_accounts("Doe")
    top_customer, top_match_score = ranked_matches[0]
    passed = (top_customer.account_number == 1000 and top_match_score == 80)
    return passed, f"top match -> account {top_customer.account_number} (score {top_match_score})"


def test_13_search_by_id_and_first_name(service):
    """Extra: '1001' and 'park' searches both put account 1001 on top."""
    id_matches = service.search_accounts("1001")
    name_matches = service.search_accounts("park")
    passed = (id_matches[0][0].account_number == 1001 and id_matches[0][1] == 100
              and name_matches[0][0].account_number == 1001)
    return passed, (f"'1001' -> account {id_matches[0][0].account_number} "
                    f"(score {id_matches[0][1]}); 'park' -> account "
                    f"{name_matches[0][0].account_number} (score {name_matches[0][1]})")


def test_14_search_no_match(service):
    """Extra: 'zzz' and blank searches return an empty result list."""
    no_match_results = service.search_accounts("zzz")
    blank_query_results = service.search_accounts("   ")
    passed = (no_match_results == [] and blank_query_results == [])
    return passed, "'zzz' -> []; blank query -> []"


# ------------------------- v1.2 user-mode cases (Customer Status radios) -------------------------
def test_15_user_mode_widget_states():
    """Extra: Existing/New User mode mapping (v1.2).

    NOTABLE: resolve_widget_states is the pure rule set the GUI applies -
    New User greys the transaction section and enables inline creation;
    Existing User reverses both and shows the balance as a display.
    """
    new_user_states = resolve_widget_states(NEW_USER_MODE)
    existing_user_states = resolve_widget_states(EXISTING_USER_MODE)
    passed = (new_user_states == {"balance_editable": True,
                                  "create_button_enabled": True,
                                  "transaction_section_enabled": False}
              and existing_user_states == {"balance_editable": False,
                                           "create_button_enabled": False,
                                           "transaction_section_enabled": True})
    return passed, (f"New User -> {new_user_states}; "
                    f"Existing -> {existing_user_states}")


# ------------------------- v1.3 optional-middle-name case -------------------------
def test_16_optional_middle_name(service):
    """Extra: middle name optional (v1.3, deliberate PDS section 8 deviation).

    NOTABLE: a blank middle stores an EMPTY field (the record keeps its
    5-field layout), full_name collapses to "Ann Lee" (no double space),
    and search still matches the full name; a provided middle must still
    be letters only.
    """
    new_customer, result_message = service.create_account("Ann", "", "Lee", "75")
    account_records = read_file_lines(ACCOUNT_FILE_NAME)
    rejected_customer, reject_message = service.create_account("Bad", "X0", "Name", "10")
    search_matches = service.search_accounts("Ann Lee")
    passed = (new_customer is not None
              and new_customer.account_number == 1002
              and new_customer.full_name == "Ann Lee"
              and account_records[-1] == "1002,Lee,Ann,,75.00"
              and search_matches[0][0].account_number == 1002
              and rejected_customer is None)
    return passed, (f"{result_message}; record -> {account_records[-1]}; "
                    f"search 'Ann Lee' -> account {search_matches[0][0].account_number}; "
                    f"middle 'X0' rejected: '{reject_message}'")


# ------------------------- v1.3.1 audit break-it cases (validator hardening) -------------------------
def test_17_huge_amount(service):
    """Extra: '1e999' in the amount field -> clean rejection, not a crash.

    NOTABLE: v1.3 and earlier raised an uncaught InvalidOperation here -
    the value is finite and positive, but quantizing it blows past the
    decimal context's 28-digit precision. customer.py v1.3.1 turns it
    into a normal (False, message) rejection, and the failed attempt
    must still land in the transaction log (PDS section 9 trail).
    """
    succeeded, result_message, _ = service.process_transaction(1000, "Deposit", "1e999")
    passed = (not succeeded
              and result_message == "Amount is too large to process"
              and stored_balance(1000) == Decimal("600.30")
              and last_log_entry().split(",")[2] == "Invalid Transaction")
    return passed, (f"Rejected: '{result_message}'; balance stayed "
                    f"{stored_balance(1000):.2f}; log -> {last_log_entry()}")


def test_18_sub_cent_amount(service):
    """Extra: '0.001' passes the positive check but rounds to $0.00.

    NOTABLE: v1.3 and earlier let it through parsing and the Customer
    layer then mislabeled the rejection "must be greater than zero"
    without logging it. v1.3.1 rejects at the validator with "Minimum
    amount is $0.01" and the attempt is logged.
    """
    succeeded, result_message, _ = service.process_transaction(1000, "Deposit", "0.001")
    passed = (not succeeded
              and result_message == "Minimum amount is $0.01"
              and stored_balance(1000) == Decimal("600.30")
              and last_log_entry().split(",")[2] == "Invalid Transaction")
    return passed, f"Rejected: '{result_message}'; balance stayed {stored_balance(1000):.2f}"


def main():
    """Fresh slate, run every case in PDS order, print the results table."""
    for data_file_path in (ACCOUNT_FILE_NAME, LOG_FILE_NAME):
        if os.path.exists(data_file_path):
            os.remove(data_file_path)
    service = BankService()  # startup() recreates both files (PDS section 12)

    test_suite = [
        ("1", "Create account (John, A, Doe, +$500 initial)",
         "Recorded in accounts.txt with ID 1000", test_1_create_account_john),
        ("2", "Enter 'abc' in the amount field",
         "Error message + transaction blocked", test_2_nonnumeric_deposit),
        ("3", "Withdrawal of -$50",
         "Error message + transaction blocked", test_3_negative_withdrawal),
        ("4", "Deposit $100 into account 1000",
         "Balance reflects +$100 (600.00)", test_4_deposit_100),
        ("5", "Withdraw $1000 from account 1000 (balance $600)",
         "Insufficient funds, balance unchanged", test_5_overdraft),
        ("6", "Clear button with 50 in the amount field",
         "Amount field cleared, other fields kept", test_6_clear_button),
        ("6.5", "Create account (park, h, j, +$100 initial)",
         "Account created, balance 100.00", test_6_5_create_account_park),
        ("7", "Reset button with full form",
         "All fields blank for a new customer", test_7_reset_button),
        ("7.5", "After reset, deposit $2000 into account 1001",
         "Processed normally, balance 2100.00", test_7_5_deposit_after_reset),
        ("8", "Extra: deposit $0.10 then $0.20 into account 1000",
         "Exactly 600.30 on file (Decimal precision)", test_8_decimal_precision),
        ("9", "Extra: create account with name 'J0hn'",
         "Blocked - letters only in name fields", test_9_invalid_name_on_creation),
        ("10", "Extra: transaction on account 9999",
         "Blocked - Account ID not found", test_10_unknown_account),
        ("11", "Extra: $0 deposit",
         "Blocked - amount must be greater than zero", test_11_zero_deposit),
        ("12", "Extra: search 'Doe' in the lookup popup logic",
         "Account 1000 ranked first (exact last name)", test_12_search_by_last_name),
        ("13", "Extra: search '1001' and 'park'",
         "Account 1001 on top (exact ID / exact first name)", test_13_search_by_id_and_first_name),
        ("14", "Extra: search 'zzz' and a blank query",
         "Empty result lists, nothing crashes", test_14_search_no_match),
        ("15", "Extra: Customer Status mode mapping (v1.2)",
         "New User greys transactions + enables Create; Existing reverses",
         test_15_user_mode_widget_states),
        ("16", "Extra: create account with NO middle name (v1.3)",
         "Created with empty middle field; provided middles still letters-only",
         test_16_optional_middle_name),
        ("17", "Extra: '1e999' in the amount field (v1.3.1)",
         "Clean rejection - too large, balance unchanged, attempt logged",
         test_17_huge_amount),
        ("18", "Extra: '0.001' in the amount field (v1.3.1)",
         "Clean rejection - minimum $0.01, balance unchanged, attempt logged",
         test_18_sub_cent_amount),
    ]

    run_timestamp = datetime.now().strftime(TIMESTAMP_FORMAT)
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
