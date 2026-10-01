"""
SimpleBankOrderly - pytest suite (PDS section 15 + edge cases).
Version: 1.7.0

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

v1.5.0 (week 6 - MySQL integration) additions:
    - the address field (customer.py default + controller forwarding) is
      tested headless, like the rest of the domain logic.
    - the MySqlAccountStore is exercised against a throwaway `customers_test`
      table in the shared `bank` database. Those tests SKIP cleanly when
      mysql-connector-python or the server is unavailable, so the file-backed
      suite stays green on any machine.

v1.6.0 (week 6 follow-up) additions:
    - the file record is now 6 fields (address included), so the file fallback
      round-trips address and Update Account works the same on both stores.
    - Update Account: service persistence/validation, controller guard + success,
      and the DB UPDATE, plus the alphabetical list and live filter helpers and
      a headless-guarded lookup-dialog smoke.

v1.7.0 (themeable UI) additions:
    - every theme defines the identical role set (a half-defined palette can
      never be activated), unknown names fall back to Gruvbox, and apply_theme
      mutates the shared THEME dict in place.
    - persistence: save/load round-trip, invalid names refused, env override
      precedence; history_tag_for_line maps COMPLETED/FAILED/CTR.
    - headless-guarded smoke: the in-app toggle recolours the live window.
"""

__version__ = "1.7.0"

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

import pytest

import theme
from bank_controller import (EXISTING_USER_MODE, FORM_FIELD_NAMES,
                             NEW_USER_MODE, BankFormController,
                             clear_transaction_fields, format_history_line,
                             new_blank_form, reset_form_fields,
                             resolve_widget_states)
from bank_store import AccountStore, BankService, TransactionLog, filter_accounts
from customer import (CTR_NOTE, DEFAULT_ADDRESS, MAX_ADDRESS_LENGTH,
                      STARTING_ACCOUNT_NUMBER, Customer, parse_positive_amount)

# NOTABLE: the DB tests never touch the real `customers` table - they use a
# throwaway table created and dropped by the fixture below.
DB_TEST_TABLE = "customers_test"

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
    """Current balance for an account as written on file (Decimal).

    v1.6.0: the record is 6 fields, so balance is index 5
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


# =========================================================================
# PDS section 15 test cases
# =========================================================================
def test_1_create_account_john(bank):
    """Test 1: Create account (John, A, Doe, +$500) -> ID 1000 on file."""
    new_customer, _message = bank.service.create_account("John", "A", "Doe", "500")
    assert new_customer is not None
    assert new_customer.account_number == 1000
    assert read_file_lines(bank.account_file) == \
        ["1000,Doe,John,A,PLEASECHANGEME,500.00"]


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
    assert account_records[-1] == "1001,j,park,h,PLEASECHANGEME,100.00"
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
    """Edge: Existing/New User mode mapping (the pure rule set).

    v1.6.0: update_button_enabled is on only in Existing User mode AND when a
    real account is loaded.
    """
    assert resolve_widget_states(NEW_USER_MODE) == {
        "balance_editable": True,
        "create_button_enabled": True,
        "update_button_enabled": False,
        "transaction_section_enabled": False,
    }
    assert resolve_widget_states(EXISTING_USER_MODE) == {
        "balance_editable": False,
        "create_button_enabled": False,
        "update_button_enabled": False,  # nothing loaded yet
        "transaction_section_enabled": True,
    }
    assert resolve_widget_states(EXISTING_USER_MODE,
                                 has_loaded_account=True)["update_button_enabled"] is True
    # even New User with a loaded account (edge) must not enable Update
    assert resolve_widget_states(NEW_USER_MODE,
                                 has_loaded_account=True)["update_button_enabled"] is False


def test_16_optional_middle_name(seeded):
    """Edge: blank middle stores an empty field; digits still rejected."""
    new_customer, _message = seeded.service.create_account("Ann", "", "Lee", "75")
    assert new_customer.account_number == 1002
    assert new_customer.full_name == "Ann Lee"  # no double space
    assert read_file_lines(seeded.account_file)[-1] == "1002,Lee,Ann,,PLEASECHANGEME,75.00"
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


# =========================================================================
# v1.5.0 - the address field (headless)
# =========================================================================
def test_40_address_defaults_to_placeholder(bank):
    """Address: creating an account with no address stores the placeholder."""
    new_customer, _message = bank.service.create_account("John", "A", "Doe", "500")
    assert new_customer.address == DEFAULT_ADDRESS


def test_41_address_round_trips_through_lookup(bank):
    """Address: a provided address survives create -> file -> lookup (v1.6.0).

    NOTABLE: the 6-field file fallback now persists address, so the round-trip
    works identically to the MySQL store (test_45_db_add_and_find).
    """
    bank.service.create_account("Ann", "", "Lee", "75", address="12 Cherry Lane")
    assert bank.service.lookup_account(1000).address == "12 Cherry Lane"


def test_42_address_too_long_is_rejected(bank):
    """Address: longer than the DB column width is blocked, nothing written."""
    _customer, message = bank.service.create_account(
        "Ann", "", "Lee", "75", address="x" * (MAX_ADDRESS_LENGTH + 1))
    assert "address" in message.lower()
    assert read_file_lines(bank.account_file) == []


def test_43_controller_forwards_address(controller):
    """Controller: the form address reaches create_account and the loaded form."""
    controller.state.user_mode = NEW_USER_MODE
    controller.state.first_name = "Ann"
    controller.state.last_name = "Lee"
    controller.state.current_balance = "250"
    controller.state.address = "9 Oak Ave"
    controller.create_inline_account()
    # The controller forwards the form address into create_account, the file
    # store persists it, and lookup reads it back.
    assert controller.state.address == "9 Oak Ave"
    assert controller.bank_service.lookup_account(1000).address == "9 Oak Ave"


# =========================================================================
# v1.5.0 - MySQL store (SKIPs cleanly when the driver/server is unavailable)
# =========================================================================
@pytest.fixture
def mysql_store():
    """Throwaway customers_test table; skips when MySQL is not reachable."""
    db_module = pytest.importorskip("db_store")
    if not db_module.MYSQL_CONNECTOR_AVAILABLE:
        pytest.skip("mysql-connector-python is not installed")
    try:
        store = db_module.MySqlAccountStore(table_name=DB_TEST_TABLE)
        store.ensure_schema()
        cursor = store.connection.cursor()
        cursor.execute(f"DELETE FROM {DB_TEST_TABLE}")
        store.connection.commit()
        cursor.close()
    except Exception as connection_error:  # server down / auth refused
        pytest.skip(f"MySQL unavailable: {connection_error}")
    yield store
    # NOTABLE: the throwaway table is dropped, never the real customers table.
    cursor = store.connection.cursor()
    cursor.execute(f"DROP TABLE IF EXISTS {DB_TEST_TABLE}")
    store.connection.commit()
    cursor.close()
    store.close()


def test_44_db_schema_has_required_columns(mysql_store):
    """DB: the customers table exposes every required column."""
    cursor = mysql_store.connection.cursor()
    cursor.execute(f"SHOW COLUMNS FROM {DB_TEST_TABLE}")
    column_names = {row[0] for row in cursor.fetchall()}
    cursor.close()
    assert {"account_number", "last_name", "first_name", "middle_name",
            "address", "balance"} <= column_names


def test_45_db_add_and_find(mysql_store):
    """DB: add_customer then find_account returns the same fields."""
    mysql_store.add_customer(1000, "Doe", "John", "A", "1 Main St", "500.00")
    found = mysql_store.find_account(1000)
    assert found is not None
    assert found.full_name == "John A Doe"
    assert found.address == "1 Main St"
    assert found.current_balance == Decimal("500.00")


def test_46_db_next_account_number(mysql_store):
    """DB: empty table -> STARTING, then MAX+1 after an insert."""
    assert mysql_store.next_account_number() == STARTING_ACCOUNT_NUMBER
    mysql_store.add_customer(1000, "Doe", "John", "A", DEFAULT_ADDRESS, "500.00")
    assert mysql_store.next_account_number() == 1001


def test_47_db_update_balance(mysql_store):
    """DB: update_balance persists an exact Decimal balance."""
    mysql_store.add_customer(1000, "Doe", "John", "A", DEFAULT_ADDRESS, "500.00")
    mysql_store.update_balance(1000, Decimal("612.34"))
    assert mysql_store.find_account(1000).current_balance == Decimal("612.34")


def test_48_db_migration_defaults_address(mysql_store, tmp_path):
    """DB: migrating the legacy file fills the placeholder address."""
    legacy_file = tmp_path / "accounts.txt"
    legacy_file.write_text("1000,Doe,John,A,500.00\n1001,j,park,h,100.00\n",
                           encoding="utf-8")
    migrated = mysql_store.migrate_from_account_file(legacy_file)
    assert migrated == 2
    assert mysql_store.find_account(1001).address == DEFAULT_ADDRESS
    assert mysql_store.find_account(1001).full_name == "park h j"


def test_49_db_service_end_to_end(mysql_store, tmp_path):
    """DB: a BankService over the MySQL store runs a full transaction flow."""
    log_file = tmp_path / "transactions.txt"
    service = BankService(mysql_store, TransactionLog(log_file, clock=FakeClock()))
    created_customer, _ = service.create_account("John", "A", "Doe", "500")
    assert created_customer.account_number == 1000
    succeeded, _message, updated_customer = service.process_transaction(
        1000, "Deposit", "100")
    assert succeeded is True
    assert updated_customer.current_balance == Decimal("600.00")
    assert mysql_store.find_account(1000).current_balance == Decimal("600.00")


# =========================================================================
# v1.6.0 - Update Account (names + address) and the smarter lookup
# =========================================================================
def test_50_file_update_account_persists_fields(bank):
    """Update: the file fallback saves edited names + address, keeps balance."""
    bank.service.create_account("John", "A", "Doe", "500", address="1 Main St")
    succeeded, message, updated = bank.service.update_account(
        1000, "Jonathan", "B", "Doe", "2 Elm St")
    assert succeeded is True
    assert updated.full_name == "Jonathan B Doe"
    reloaded = bank.service.lookup_account(1000)
    assert reloaded.address == "2 Elm St"
    assert reloaded.current_balance == Decimal("500.00")  # untouched
    assert read_file_lines(bank.account_file) == \
        ["1000,Doe,Jonathan,B,2 Elm St,500.00"]


def test_51_update_account_validation(bank):
    """Update: bad names, a bad address, and an unknown id are all rejected."""
    bank.service.create_account("John", "A", "Doe", "500")
    succeeded, message, _ = bank.service.update_account(1000, "J0hn", "A", "Doe", "x")
    assert succeeded is False and "names" in message.lower()
    succeeded, message, _ = bank.service.update_account(
        1000, "John", "A", "Doe", "x" * (MAX_ADDRESS_LENGTH + 1))
    assert succeeded is False and "address" in message.lower()
    succeeded, message, _ = bank.service.update_account(9999, "Ann", "", "Lee", "x")
    assert succeeded is False and message == "Account ID not found"


def test_52_controller_update_requires_loaded_account(controller):
    """Controller: Update Account with nothing loaded returns an error."""
    update = controller.update_account()
    assert update.error == "Load an account before updating"
    assert update.info is None


def test_53_controller_update_account_success(john_controller):
    """Controller: a loaded account's edited address is saved and echoed back."""
    john_controller.state.address = "9 Oak Ave"
    update = john_controller.update_account()
    assert update.error is None
    assert "updated" in update.info.lower()
    assert john_controller.state.address == "9 Oak Ave"
    assert john_controller.bank_service.lookup_account(1000).address == "9 Oak Ave"


def test_54_db_update_account_fields(mysql_store):
    """DB: update_account rewrites names + address and leaves balance alone."""
    mysql_store.add_customer(1000, "Doe", "John", "A", "1 Main St", "500.00")
    mysql_store.update_account(Customer("Jonathan", "B", "Doe", 1000, "500.00",
                                        address="2 Elm St"))
    found = mysql_store.find_account(1000)
    assert found.full_name == "Jonathan B Doe"
    assert found.address == "2 Elm St"
    assert found.current_balance == Decimal("500.00")


def test_55_list_accounts_alphabetically(bank):
    """Lookup: accounts come back sorted by last, then first (case-insensitive)."""
    bank.service.create_account("Mia", "", "Zephyr", "10")   # 1000
    bank.service.create_account("Ann", "", "Baker", "20")    # 1001
    bank.service.create_account("Bob", "", "adams", "30")    # 1002
    ordered = bank.service.list_accounts_alphabetically()
    assert [customer.last_name for customer in ordered] == ["adams", "Baker", "Zephyr"]


def test_56_filter_accounts():
    """Lookup: filter_accounts matches account-number or name substrings."""
    customers = [Customer("Ann", "", "Lee", 1002, "10.00"),
                 Customer("John", "A", "Doe", 1000, "20.00")]
    assert filter_accounts(customers, "") == customers          # blank -> all
    assert [c.account_number for c in filter_accounts(customers, "doe")] == [1000]
    assert [c.account_number for c in filter_accounts(customers, "1002")] == [1002]
    assert filter_accounts(customers, "zzz") == []              # no match


def test_57_lookup_dialog_autoloads_alphabetically(seeded):
    """Smoke: the lookup dialog auto-loads the roster A-Z, or SKIPs headless."""
    tk = pytest.importorskip("tkinter")
    from bank_gui import CustomerLookupDialog
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("no display available for tkinter")
    root.withdraw()
    dialog = CustomerLookupDialog(root, seeded.service, on_account_selected=None)
    assert [c.account_number for c in dialog.all_accounts] == [1000, 1001]
    dialog.lookup_window.destroy()
    root.destroy()


# =========================================================================
# v1.7.0 - theme registry, persistence, and the live toggle
# =========================================================================
@pytest.fixture(autouse=True)
def restore_active_theme():
    """Snapshot the shared THEME dict and restore it after every test.

    NOTABLE: theme.apply_theme mutates THEME in place, so without this a theme
    test could leak its palette into later tests (the app and tests share the
    same dict object).
    """
    snapshot = dict(theme.THEME)
    yield
    theme.THEME.clear()
    theme.THEME.update(snapshot)


def test_58_every_theme_defines_the_same_roles():
    """Themes: every palette must define the identical role set, all hex."""
    required_roles = set(theme.THEME_KEYS)
    for theme_name, palette in theme.THEMES.items():
        assert set(palette) == required_roles, f"{theme_name} has the wrong roles"
        for role, colour in palette.items():
            assert isinstance(colour, str) and colour.startswith("#") \
                and len(colour) == 7, f"{theme_name}.{role} is not a hex colour"


def test_59_apply_theme_mutates_the_shared_dict():
    """Themes: apply_theme updates THEME in place (old references follow)."""
    shared_identity = id(theme.THEME)
    theme.apply_theme("Cloud Blue")
    assert id(theme.THEME) == shared_identity
    assert theme.THEME["base"] == theme.THEMES["Cloud Blue"]["base"]
    theme.apply_theme("Gruvbox")
    assert theme.THEME["base"] == theme.THEMES["Gruvbox"]["base"]


def test_60_unknown_theme_falls_back_to_gruvbox():
    """Themes: an unknown name resolves to the Gruvbox default."""
    resolved_name = theme.apply_theme("No Such Theme")
    assert resolved_name == theme.DEFAULT_THEME_NAME
    assert theme.THEME == theme.THEMES[theme.DEFAULT_THEME_NAME]


def test_61_history_tag_for_line():
    """Themes: history rows map to success/error/warning/None correctly."""
    assert theme.history_tag_for_line(
        "2026-01-02 03:04:05-Deposit-100-COMPLETED | ok") == "success"
    assert theme.history_tag_for_line(
        "2026-01-02 03:04:05-Deposit-0.00-FAILED | bad") == "error"
    assert theme.history_tag_for_line(
        "ts-Deposit-10000-COMPLETED | Currency Transaction Report (CTR) required"
    ) == "warning"          # CTR wins over COMPLETED
    assert theme.history_tag_for_line("SimpleBankOrderly ready.") is None


def test_62_theme_persistence_round_trip(tmp_path):
    """Themes: save/load round-trips a valid name; invalid names are refused."""
    settings = str(tmp_path / ".bank_theme")
    assert theme.load_saved_theme(settings) is None
    assert theme.save_theme("Cloud Blue", settings) is True
    assert theme.load_saved_theme(settings) == "Cloud Blue"
    assert theme.save_theme("Nope", settings) is False


def test_63_resolve_startup_theme_precedence(monkeypatch, tmp_path):
    """Themes: env override > saved file > Gruvbox default."""
    settings = str(tmp_path / ".bank_theme")
    assert theme.resolve_startup_theme(settings) == theme.DEFAULT_THEME_NAME
    theme.save_theme("Cloud Blue", settings)
    assert theme.resolve_startup_theme(settings) == "Cloud Blue"
    monkeypatch.setenv("BANK_THEME", "Gruvbox")
    assert theme.resolve_startup_theme(settings) == "Gruvbox"


def test_64_gui_theme_toggle_recolors(monkeypatch, tmp_path, bank):
    """Smoke: the in-app toggle recolours the live window, or SKIPs headless."""
    tk = pytest.importorskip("tkinter")
    from bank_gui import SimpleBankApp
    # Redirect persistence so toggling never writes the repo's .bank_theme.
    monkeypatch.setattr(theme, "SETTINGS_FILE_NAME", str(tmp_path / ".bank_theme"))
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("no display available for tkinter")
    root.withdraw()
    app = SimpleBankApp(root, bank_service=bank.service)
    app._on_theme_change("Cloud Blue")
    assert theme.THEME["base"] == theme.THEMES["Cloud Blue"]["base"]
    assert app.active_theme_name == "Cloud Blue"
    app._on_theme_change("Gruvbox")
    assert theme.THEME["base"] == theme.THEMES["Gruvbox"]["base"]
    assert app.active_theme_name == "Gruvbox"
    root.destroy()


if __name__ == "__main__":
    import sys
    sys.exit(pytest.main([__file__, "-v"]))
