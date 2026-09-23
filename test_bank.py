"""
SimpleBankOrderly - pytest suite (PDS section 15 + edge cases).
Version: 1.4.0

v1.4.0 rewrote the old hand-rolled runner as a real pytest suite:

    run with:   pytest test_bank.py -v
    or:         python3 test_bank.py        (calls pytest.main on itself)

Testability changes this suite demonstrates:
    - every test is isolated: a `bank` fixture builds AccountStore and
      TransactionLog over pytest's tmp_path, so no test touches the repo's
      accounts.txt / transactions.txt and no state leaks between tests.
    - time is frozen with FakeClock, so the timestamp written to the log is
      asserted exactly instead of being "whatever the wall clock says".
    - the GUI button logic is exercised through BankFormController with no
      tkinter and no display.
    - one optional smoke test builds the real window and SKIPS when there is
      no display (so the suite is green on a headless box).

PDS test numbers 1-7.5 are kept in the test names. Tests 8+ are the extra
"try to break it" / edge cases the professor asked us to call out.
"""

__version__ = "1.4.0"

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

import pytest

from bank_controller import (EXISTING_USER_MODE, FORM_FIELD_NAMES,
                             NEW_USER_MODE, BankFormController,
                             clear_transaction_fields, format_history_line,
                             new_blank_form, reset_form_fields,
                             resolve_widget_states)
from bank_store import AccountStore, BankService, TransactionLog
from customer import CTR_NOTE, parse_positive_amount

# ------------------------- Test doubles / fixtures -------------------------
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

    service: BankService
    account_file: object
    log_file: object
    clock: FakeClock


@pytest.fixture
def bank(tmp_path):
    """Fresh, isolated BankService writing to tmp_path with a frozen clock."""
    clock = FakeClock()
    account_file = tmp_path / "accounts.txt"
    log_file = tmp_path / "transactions.txt"
    service = BankService(AccountStore(account_file),
                          TransactionLog(log_file, clock=clock))
    return BankHarness(service, account_file, log_file, clock)


@pytest.fixture
def john(bank):
    """PDS baseline: account 1000 for John A Doe with a $500.00 balance."""
    bank.service.create_account("John", "A", "Doe", "500")
    return bank


@pytest.fixture
def seeded(john):
    """PDS baseline plus account 1001 for park h j with $100.00."""
    john.service.create_account("park", "h", "j", "100")
    return john


@pytest.fixture
def controller(bank):
    """Headless controller over the fresh bank and the same frozen clock."""
    return BankFormController(bank.service, clock=bank.clock)


@pytest.fixture
def john_controller(john):
    """Headless controller with account 1000 really loaded into the form."""
    form = BankFormController(john.service, clock=john.clock)
    form.load_customer(john.service.lookup_account(1000))
    return form


# ------------------------- File inspection helpers -------------------------
def read_file_lines(file_path):
    """Non-blank lines of a data file, newline-stripped."""
    with open(file_path, "r", encoding="utf-8") as data_file:
        return [line.rstrip("\n") for line in data_file if line.strip()]


def stored_balance(harness, account_number):
    """Current balance for an account as written in accounts.txt (Decimal)."""
    for record_line in read_file_lines(harness.account_file):
        record_fields = record_line.split(",")
        if record_fields[0] == str(account_number):
            return Decimal(record_fields[4])
    return None


def last_log_entry(harness):
    """Most recent transactions.txt entry, or empty string."""
    log_lines = read_file_lines(harness.log_file)
    return log_lines[-1] if log_lines else ""


# =========================================================================
# PDS section 15 test cases
# =========================================================================
def test_1_create_account_john(bank):
    """Test 1: Create account (John, A, Doe, +$500) -> ID 1000 on file."""
    new_customer, _message = bank.service.create_account("John", "A", "Doe", "500")
    assert new_customer is not None
    assert new_customer.account_number == 1000
    assert read_file_lines(bank.account_file) == ["1000,Doe,John,A,500.00"]


def test_2_nonnumeric_deposit(john):
    """Test 2: 'abc' in the amount field -> error + transaction blocked."""
    succeeded, message, _ = john.service.process_transaction(1000, "Deposit", "abc")
    assert succeeded is False
    assert "numeric" in message.lower()
    assert stored_balance(john, 1000) == Decimal("500.00")


def test_3_negative_withdrawal(john):
    """Test 3: -$50 withdrawal -> error + transaction blocked."""
    succeeded, message, _ = john.service.process_transaction(1000, "Withdrawal", "-50")
    assert succeeded is False
    assert "greater than zero" in message.lower()
    assert stored_balance(john, 1000) == Decimal("500.00")


def test_4_deposit_100(john):
    """Test 4: Deposit $100 into account 1000 -> balance rises to $600."""
    succeeded, _message, updated_customer = john.service.process_transaction(
        1000, "Deposit", "100")
    assert succeeded is True
    assert updated_customer.current_balance == Decimal("600.00")
    assert stored_balance(john, 1000) == Decimal("600.00")
    assert last_log_entry(john).split(",")[:4] == ["1000", "100.00", "Deposit", "600.00"]


def test_5_overdraft(john):
    """Test 5: Withdraw $1000 from account 1000 (balance $600) -> blocked."""
    john.service.process_transaction(1000, "Deposit", "100")  # bring to 600
    succeeded, message, _ = john.service.process_transaction(1000, "Withdrawal", "1000")
    assert succeeded is False
    assert "insufficient" in message.lower()
    assert stored_balance(john, 1000) == Decimal("600.00")


def test_6_clear_button():
    """Test 6: Clear button with '50' in the amount -> amount field blank."""
    form = new_blank_form()
    form.first_name = "John"
    form.account_number = "1000"
    form.transaction_amount = "50"
    cleared_form = clear_transaction_fields(form)
    assert cleared_form.transaction_amount == ""
    assert cleared_form.first_name == "John"  # Clear leaves other fields alone


def test_6_5_create_account_park(seeded):
    """Test 6.5: Create account (park, h, j, +$100) -> created with $100."""
    account_records = read_file_lines(seeded.account_file)
    assert account_records[-1] == "1001,j,park,h,100.00"
    assert stored_balance(seeded, 1001) == Decimal("100.00")


def test_7_reset_button():
    """Test 7: Reset button -> every form field blank for the next customer."""
    form = new_blank_form()
    form.user_mode = NEW_USER_MODE
    form.first_name = "park"
    form.middle_name = "h"
    form.last_name = "j"
    form.account_number = "1001"
    form.current_balance = "100.00"
    form.transaction_type = "Deposit"
    form.transaction_amount = "2000"
    reset_form = reset_form_fields(form)
    assert all(getattr(reset_form, field_name) == "" for field_name in FORM_FIELD_NAMES)
    assert reset_form.loaded_account_number is None
    # the two radios return to their defaults, not to a blank state
    assert reset_form.user_mode == EXISTING_USER_MODE
    assert reset_form.transaction_type == "Deposit"


def test_7_5_deposit_after_reset(seeded):
    """Test 7.5: After reset, deposit $2000 into account 1001 -> processes."""
    succeeded, _message, updated_customer = seeded.service.process_transaction(
        1001, "Deposit", "2000")
    assert succeeded is True
    assert updated_customer.current_balance == Decimal("2100.00")
    assert stored_balance(seeded, 1001) == Decimal("2100.00")
    assert last_log_entry(seeded).split(",")[:4] == ["1001", "2000.00", "Deposit", "2100.00"]


# =========================================================================
# Extra "try to break it" / edge cases
# =========================================================================
def test_8_decimal_precision(john):
    """Edge: $0.10 then $0.20 deposits land on EXACTLY $600.30 (not float)."""
    john.service.process_transaction(1000, "Deposit", "100")   # 500 -> 600
    assert john.service.process_transaction(1000, "Deposit", "0.10")[0] is True
    assert john.service.process_transaction(1000, "Deposit", "0.20")[0] is True
    assert stored_balance(john, 1000) == Decimal("600.30")


def test_9_invalid_name_on_creation(john):
    """Edge: name 'J0hn' contains digits -> account creation blocked."""
    rejected_customer, message = john.service.create_account("J0hn", "A", "Doe", "50")
    assert rejected_customer is None
    assert "names" in message.lower()
    assert len(read_file_lines(john.account_file)) == 1  # still only account 1000


def test_10_unknown_account(john):
    """Edge: transaction on account 9999 -> Account ID not found."""
    succeeded, message, found_customer = john.service.process_transaction(
        9999, "Deposit", "10")
    assert succeeded is False
    assert message == "Account ID not found"
    assert found_customer is None


def test_11_zero_deposit(john):
    """Edge: $0 deposit -> blocked (only positive values allowed)."""
    succeeded, message, _ = john.service.process_transaction(1000, "Deposit", "0")
    assert succeeded is False
    assert "greater than zero" in message.lower()
    assert stored_balance(john, 1000) == Decimal("500.00")


def test_12_search_by_last_name(seeded):
    """Edge: 'Doe' search -> account 1000 ranked first (exact last name)."""
    top_customer, top_score = seeded.service.search_accounts("Doe")[0]
    assert top_customer.account_number == 1000
    assert top_score == 80


def test_13_search_by_id_and_first_name(seeded):
    """Edge: '1001' and 'park' searches both put account 1001 on top."""
    id_matches = seeded.service.search_accounts("1001")
    name_matches = seeded.service.search_accounts("park")
    assert id_matches[0][0].account_number == 1001
    assert id_matches[0][1] == 100
    assert name_matches[0][0].account_number == 1001


def test_14_search_no_match(seeded):
    """Edge: 'zzz' and blank searches return an empty result list."""
    assert seeded.service.search_accounts("zzz") == []
    assert seeded.service.search_accounts("   ") == []


def test_15_user_mode_widget_states():
    """Edge: Existing/New User mode mapping (the pure rule set)."""
    assert resolve_widget_states(NEW_USER_MODE) == {
        "balance_editable": True,
        "create_button_enabled": True,
        "transaction_section_enabled": False,
    }
    assert resolve_widget_states(EXISTING_USER_MODE) == {
        "balance_editable": False,
        "create_button_enabled": False,
        "transaction_section_enabled": True,
    }


def test_16_optional_middle_name(seeded):
    """Edge: blank middle stores an empty field; digits still rejected."""
    new_customer, _message = seeded.service.create_account("Ann", "", "Lee", "75")
    assert new_customer.account_number == 1002
    assert new_customer.full_name == "Ann Lee"  # no double space
    assert read_file_lines(seeded.account_file)[-1] == "1002,Lee,Ann,,75.00"
    assert seeded.service.search_accounts("Ann Lee")[0][0].account_number == 1002
    rejected_customer, _ = seeded.service.create_account("Bad", "X0", "Name", "10")
    assert rejected_customer is None


def test_17_huge_amount(john):
    """Edge: '1e999' -> clean 'too large' rejection, never a crash."""
    succeeded, message, _ = john.service.process_transaction(1000, "Deposit", "1e999")
    assert succeeded is False
    assert message == "Amount is too large to process"
    assert stored_balance(john, 1000) == Decimal("500.00")
    assert last_log_entry(john).split(",")[2] == "Invalid Transaction"


def test_18_sub_cent_amount(john):
    """Edge: '0.001' rounds to $0.00 -> 'Minimum amount is $0.01', logged."""
    succeeded, message, _ = john.service.process_transaction(1000, "Deposit", "0.001")
    assert succeeded is False
    assert message == "Minimum amount is $0.01"
    assert stored_balance(john, 1000) == Decimal("500.00")
    assert last_log_entry(john).split(",")[2] == "Invalid Transaction"


# ------------------------- v1.4.0 input-limit / reporting edge cases -------------------------
def test_19_single_transaction_over_limit(john):
    """Edge (v1.4.0): $10,000.01 single deposit is over the limit -> blocked.

    NOTABLE: this is the "reasonable input limit" rule - no single amount
    may exceed MAX_TRANSACTION_AMOUNT, so a slipped decimal point can't move
    an enormous sum. The attempt is logged as an Invalid Transaction.
    """
    succeeded, message, _ = john.service.process_transaction(1000, "Deposit", "10000.01")
    assert succeeded is False
    assert "maximum transaction limit" in message.lower()
    assert "$10,000.00" in message
    assert stored_balance(john, 1000) == Decimal("500.00")
    assert last_log_entry(john).split(",")[2] == "Invalid Transaction"


def test_20_reporting_threshold_triggers_ctr(john):
    """Edge (v1.4.0): exactly $10,000 -> allowed AND flagged for a CTR.

    NOTABLE: the assignment note - a $10,000 transaction triggers a
    reporting process. The transaction succeeds and the result message plus
    the stored log line carry the Currency Transaction Report note.
    """
    succeeded, message, updated_customer = john.service.process_transaction(
        1000, "Deposit", "10000")
    assert succeeded is True
    assert updated_customer.current_balance == Decimal("10500.00")
    assert message.endswith(CTR_NOTE)
    assert stored_balance(john, 1000) == Decimal("10500.00")
    assert "10000.00,Deposit,10500.00" in last_log_entry(john)


def test_21_initial_deposit_over_limit(bank):
    """Edge (v1.4.0): account creation with a $10,000.01 initial is blocked."""
    new_customer, message = bank.service.create_account("Rich", "R", "Name", "10000.01")
    assert new_customer is None
    assert "maximum transaction limit" in message.lower()
    assert read_file_lines(bank.account_file) == []  # nothing written


def test_22_initial_deposit_at_limit_reports(bank):
    """Edge (v1.4.0): a $10,000 initial deposit succeeds and notes the CTR."""
    new_customer, message = bank.service.create_account("Rich", "R", "Name", "10000")
    assert new_customer is not None
    assert message.endswith(CTR_NOTE)
    assert stored_balance(bank, 1000) == Decimal("10000.00")


def test_23_injected_clock_is_used(bank):
    """Edge (v1.4.0): the injected clock, not datetime.now, stamps the log."""
    bank.service.create_account("John", "A", "Doe", "500")
    assert last_log_entry(bank).endswith("2026-01-02 03:04:05")


def test_24_whitespace_amount_is_trimmed(john):
    """Edge: '  100  ' is accepted and processed as $100."""
    succeeded, _message, updated_customer = john.service.process_transaction(
        1000, "Deposit", "  100  ")
    assert succeeded is True
    assert updated_customer.current_balance == Decimal("600.00")


def test_25_withdraw_exact_balance_allowed(john):
    """Edge: withdrawing exactly the balance is allowed (balance -> $0.00)."""
    succeeded, _message, updated_customer = john.service.process_transaction(
        1000, "Withdrawal", "500")
    assert succeeded is True
    assert updated_customer.current_balance == Decimal("0.00")


def test_26_case_insensitive_search(seeded):
    """Edge: 'dOe' matches as well as 'Doe'."""
    assert seeded.service.search_accounts("dOe")[0][0].account_number == 1000


# =========================================================================
# BankFormController - the button logic, tested with NO tkinter
# =========================================================================
def test_27_controller_update_transaction(john_controller):
    """Controller: a successful update writes history, updates balance, clears."""
    john_controller.state.transaction_type = "Deposit"
    john_controller.state.transaction_amount = "100"
    update = john_controller.update_transaction()
    assert update.error is None
    assert "2026-01-02 03:04:05-Deposit-100-COMPLETED" in update.history_line
    assert john_controller.state.current_balance == "600.00"
    assert john_controller.state.transaction_amount == ""  # PDS section 9


def test_28_controller_update_error(john_controller):
    """Controller: an empty amount returns an error and a FAILED history row."""
    john_controller.state.transaction_amount = ""
    update = john_controller.update_transaction()
    assert update.error == "Enter an amount before updating"
    assert update.history_line.endswith("FAILED | Enter an amount before updating")
    assert john_controller.state.transaction_amount == ""


def test_29_controller_create_inline_account(controller):
    """Controller: inline creation keeps data and flips to Existing User."""
    controller.state.user_mode = NEW_USER_MODE
    controller.state.first_name = "Ann"
    controller.state.middle_name = ""
    controller.state.last_name = "Lee"
    controller.state.current_balance = "250"
    update = controller.create_inline_account()
    assert update.error is None
    assert "Account 1000 created" in update.info
    assert controller.state.user_mode == EXISTING_USER_MODE
    assert controller.state.account_number == "1000"
    assert controller.state.current_balance == "250.00"
    assert controller.state.loaded_account_number == 1000


def test_30_controller_create_inline_account_error(controller):
    """Controller: invalid names return an error and stay in New User mode."""
    controller.state.user_mode = NEW_USER_MODE
    controller.state.first_name = "J0hn"
    controller.state.last_name = "Doe"
    controller.state.current_balance = "50"
    update = controller.create_inline_account()
    assert update.error is not None
    assert controller.state.user_mode == NEW_USER_MODE


def test_31_controller_set_user_mode_blanks_draft_balance(controller):
    """Controller: leaving New User with no loaded account blanks the draft."""
    controller.set_user_mode(NEW_USER_MODE)
    controller.state.current_balance = "50"
    controller.set_user_mode(EXISTING_USER_MODE)
    assert controller.state.current_balance == ""


def test_32_controller_set_user_mode_keeps_loaded_balance(john_controller):
    """Controller: a loaded account's real balance is never blanked."""
    john_controller.set_user_mode(NEW_USER_MODE)
    john_controller.set_user_mode(EXISTING_USER_MODE)
    assert john_controller.state.current_balance == "500.00"  # loaded earlier


def test_33_controller_clear_and_reset(john_controller):
    """Controller: Clear blanks only the amount; Reset blanks everything."""
    john_controller.state.transaction_amount = "50"
    cleared = john_controller.clear_amount()
    assert cleared.error is None
    assert john_controller.state.transaction_amount == ""
    assert john_controller.state.first_name == "John"  # Clear is targeted
    john_controller.reset()
    assert all(getattr(john_controller.state, name) == "" for name in FORM_FIELD_NAMES)
    assert john_controller.state.loaded_account_number is None
    assert john_controller.state.user_mode == EXISTING_USER_MODE
    assert john_controller.state.transaction_type == "Deposit"


def test_34_controller_load_customer(controller):
    """Controller: loading a real account fills the form in Existing mode."""
    created_customer, _ = controller.bank_service.create_account(
        "John", "A", "Doe", "500")
    controller.load_customer(created_customer)
    assert controller.state.user_mode == EXISTING_USER_MODE
    assert controller.state.first_name == "John"
    assert controller.state.account_number == "1000"
    assert controller.state.current_balance == "500.00"
    assert controller.state.loaded_account_number == 1000


# =========================================================================
# Pure functions and backwards-compatibility
# =========================================================================
def test_35_format_history_line():
    """Pure: the PDS section 4 row format, including the blank-amount case."""
    line = format_history_line("2026-01-02 03:04:05", "Deposit", "100", True, "ok")
    assert line == "2026-01-02 03:04:05-Deposit-100-COMPLETED | ok"
    blank = format_history_line("ts", "Deposit", "   ", False, "bad")
    assert blank == "ts-Deposit-0.00-FAILED | bad"


def test_36_parse_positive_amount_limit():
    """Pure: the validator enforces the optional ceiling passed by callers."""
    value, error = parse_positive_amount("10000", maximum=Decimal("10000.00"))
    assert value == Decimal("10000.00") and error is None
    value, error = parse_positive_amount("10000.01", maximum=Decimal("10000.00"))
    assert value is None and "maximum" in error.lower()


def test_37_bank_gui_reexports_helpers():
    """Compat: bank_gui still exports the moved helpers (imports headless)."""
    import bank_gui
    assert bank_gui.EXISTING_USER_MODE == EXISTING_USER_MODE
    assert bank_gui.NEW_USER_MODE == NEW_USER_MODE
    assert bank_gui.resolve_widget_states(NEW_USER_MODE)["balance_editable"] is True
    assert bank_gui.FORM_FIELD_NAMES == FORM_FIELD_NAMES


def test_38_tests_write_to_tmp_not_repo(bank, tmp_path):
    """Isolation: each test's data files live under pytest's tmp_path.

    NOTABLE: this is the fix for the old runner deleting the repo's own
    accounts.txt / transactions.txt before every run.
    """
    bank.service.create_account("John", "A", "Doe", "500")
    assert bank.account_file.exists()
    assert bank.account_file.parent == tmp_path
    assert bank.log_file.parent == tmp_path


def test_39_gui_view_constructs(bank):
    """Smoke: the real window builds over an injected service, or SKIP.

    NOTABLE: pytest.importorskip + a TclError guard keep this green on a
    headless machine (no tkinter / no DISPLAY), where the rest of the suite
    already covers the logic.
    """
    tk = pytest.importorskip("tkinter")
    from bank_gui import SimpleBankApp
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("no display available for tkinter")
    root.withdraw()
    app = SimpleBankApp(root, bank_service=bank.service)
    assert app.controller is not None
    assert app.controller.state.user_mode == EXISTING_USER_MODE
    root.destroy()


if __name__ == "__main__":
    import sys
    sys.exit(pytest.main([__file__, "-v"]))
