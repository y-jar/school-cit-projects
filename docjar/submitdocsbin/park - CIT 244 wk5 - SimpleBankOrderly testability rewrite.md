# CIT 244 - Week 5 Assignment - SimpleBankOrderly Testability Rewrite

**Student:** park  
**Project:** SimpleBankOrderly (v1.4.0)  
**Assignment:** Week 5 - feed the orderly bank code to an AI with a prompt that improves test-ability, run the resulting pytest suite, and record every step.

This document bundles the three things the assignment asks to record:

1. the prompt(s) and the AI responses,
2. the test-optimized version of the script,
3. the complete results of the test run.

***
## 1. Prompt(s) and AI response(s)

-----------------------------

prompt 1:
How would you re-write this code with the idea of improving test-ability?  Give details on the differences between the input code and the output, more testable, code.

Responce:
I found the project you're in (wk5): customer.py, bank_store.py, bank_gui.py, test_bank.py, plus results.md. Since no code was pasted, I'll assume "this code" = the SimpleBankOrderly project, with the bulk of the rewrite aimed at bank_gui.py (the least testable part) and test_bank.py. Tell me if you meant a different file.
Good news: the architecture is already half-there. customer.py is pure and testable, and bank_store.py is separated from the GUI. The remaining testability debt is concentrated in the GUI layer, a few hidden dependencies, and the hand-rolled test runner.
Where testability breaks today
bank_gui.py the big one
- SimpleBankApp.__init__ (bank_gui.py:431) builds live widgets, so the class can't be instantiated without a Tk root/display. Its real logic can't be tested at all.
- Handlers entangle four concerns e.g. _on_update (bank_gui.py:639) reads StringVars, calls the service, calls datetime.now(), appends to a widget, calls messagebox, and clears a field, all in one method.
- State lives in tk.StringVars (bank_gui.py:438-448), so tests can only reach the few extracted pure helpers, never the actual state machine.
- messagebox.* and datetime.now() (bank_gui.py:645) are un-injectable blocking, non-deterministic, must be patched.
- main() calls tk.Tk() (bank_gui.py:710), so importing is safe but running is not.
bank_store.py
- TransactionLog.append_entry calls datetime.now() internally (bank_store.py:132) → timestamps are non-deterministic and untestable.
- BankService.__init__ self-constructs real stores (bank_store.py:153) → tests hit the working directory.
test_bank.py
- Deletes and recreates files in the CWD (test_bank.py:314) and depends on shared mutable state across ordered tests (test 8 assumes balances built by tests 4/6.5/7.5). Fragile and order-coupled.
- Custom runner returning (bool, summary) tuples (test_bank.py:375) instead of assertions no fixtures, no isolation, no tmp_path.
Already good: validators/as_money/Customer are pure; AccountStore/TransactionLog already accept injected paths; pure helpers (resolve_widget_states, format_history_line) prove the pattern works.
Rewrite strategy: passive view + controller
Introduce a presentation-agnostic controller that owns plain-Python state and business-of-the-screen logic. The tkinter code becomes a dumb view that renders controller state and forwards user intent. This is Model–View–Presenter (passive view).
1. BankFormController (new, no tkinter) holds a FormState dataclass, exposes intent methods (set_user_mode, update_transaction, load_customer, reset_form, create_inline_account), and returns a ViewUpdate describing what the screen should do (balance text, message to show, enabled flags).
2. Inject the clock into TransactionLog/BankService so timestamps are deterministic.
3. Inject the notifier (a callable) instead of calling messagebox inside logic.
4. Move all tests to pytest with fixtures and tmp_path.
Concrete before/after
State source of truth moves out of Tk:
# BEFORE (bank_gui.py:438-448) state is only reachable via widgets
self.user_mode_var = tk.StringVar(value=EXISTING_USER_MODE)
self.first_name_var = tk.StringVar()
...
# AFTER plain dataclass, trivially assertable
@dataclass
class FormState:
    user_mode: str = EXISTING_USER_MODE
    first_name: str = ""
    ...
    loaded_account_number: int | None = None
_on_update split into testable controller + dumb view:
# BEFORE (bank_gui.py:639-654) service + clock + widget + popup + state all mixed
def _on_update(self):
    succeeded, msg, customer = self.bank_service.process_transaction(...)
    timestamp_text = datetime.now().strftime(TIMESTAMP_FORMAT)
    self._append_history_line(format_history_line(...))
    if succeeded: self.current_balance_var.set(...)
    else: messagebox.showerror(...)
    self._clear_transaction_inputs()
# AFTER controller is unit-testable with a fake service + fixed clock
class BankFormController:
    def __init__(self, bank_service, clock=datetime.now):
        self.bank_service = bank_service
        self.clock = clock
        self.state = FormState()
    def update_transaction(self) -> ViewUpdate:
        succeeded, msg, customer = self.bank_service.process_transaction(
            self.state.account_number, self.state.transaction_type,
            self.state.transaction_amount)
        line = format_history_line(self.clock().strftime(TIMESTAMP_FORMAT), ...)
        if succeeded:
            self.state.current_balance = f"{customer.current_balance:.2f}"
        self.state.transaction_amount = ""
        return ViewUpdate(history_line=line, error=None if succeeded else msg, ...)
Deterministic time (removes hidden dependency at bank_store.py:132):
# BEFORE
class TransactionLog:
    def append_entry(self, ...):
        timestamp_text = datetime.now().strftime(TIMESTAMP_FORMAT)
# AFTER
class TransactionLog:
    def __init__(self, log_file_path=LOG_FILE_NAME, clock=datetime.now):
        self.clock = clock
    def append_entry(self, ...):
        timestamp_text = self.clock().strftime(TIMESTAMP_FORMAT)
Notes/notifications (removes messagebox from logic, cf. bank_gui.py:584, 652):
# BEFORE logic drives the UI directly
messagebox.showerror("Transaction Failed", result_message, parent=...)
# AFTER controller returns it; only the view decides how to show it
return ViewUpdate(error=result_message)
The view shrinks to wiring:
def _on_update(self):
    view_update = self.controller.update_transaction()
    if view_update.history_line:
        self._append_history_line(view_update.history_line)
    self._sync_from_state()          # push FormState -> StringVars/widgets
    if view_update.error:
        messagebox.showerror("Transaction Failed", view_update.error, parent=self.root_window)
Test harness rewrite
- Replace the custom runner (test_bank.py:312-388) with pytest functions using assert. The existing pass/fail logic transplants directly.
- Use tmp_path fixtures so no test touches the repo's accounts.txt/transactions.txt; construct BankService(AccountStore(tmp_path/"a.txt"), TransactionLog(tmp_path/"t.txt", clock=FakeClock())).
- A FakeClock makes log lines and history rows byte-for-byte reproducible.
- Unit-test the BankFormController with a FakeBankService no tkinter, no display. This finally covers what tests 6/7/15 only approximated via standalone helpers.
- Keep a @pytest.mark.skipif(not TKINTER_AVAILABLE) smoke test that builds the window under xvfb for construction-only checks.
- Keep results.md as the human log; generate its table from the pytest session.
Difference summary
Aspect	Input code	Rewritten code
State	tk.StringVars inside the app	FormState dataclass in a controller
GUI logic	In SimpleBankApp handlers	BankFormController (no tkinter)
Time	datetime.now() inline (bank_store.py:132, bank_gui.py:645)	Injected clock
Errors	messagebox called from logic	Returned in ViewUpdate, shown by view
File paths	CWD files, deleted by tests	tmp_path injection
Test framework	Hand-rolled main() + tuples	pytest + fixtures + assert
Test isolation	Order-dependent shared state	Per-test temp files + fake clock/service
GUI coverage	None (logic only)	Controller fully covered; smoke test for view
Tradeoff to weigh: the controller adds one indirection layer and some boilerplate to keep view and state in sync (_sync_from_state). For this project size that's the standard cost of a passive view, and it's what buys real headless coverage of the button handlers.
Want me to implement this? If so, should I scope it to (a) bank_gui.py + test_bank.py only, or (b) the whole project including the clock injection into bank_store.py? I can also keep the existing test_bank.py runner alongside a new pytest suite if the assignment requires the current format.


--------------------------------

prompt:


> NOTE: refined prompt(s) (the version that also specifies the input limits / $10,000 reporting rule) can be appended here.

***
## 2. Test-optimized script (v1.4.0)

### customer.py

```python
"""
SimpleBankOrderly - Customer domain module.
Version: 1.4.0

Holds the Customer class (the business logic for a single bank account,
per the professor's requirement that business logic live apart from the
GUI) plus the project-wide constants and input validators shared by
every other module.

v1.1 change: all money is decimal.Decimal, never float - balances and
amounts are quantized to MONEY_QUANTUM (two decimal places) so file
records and arithmetic stay exact.

v1.3.1 changes (logic-audit fixes):
    - parse_positive_amount survives absurd input: values too large to
      quantize within the decimal context's 28-digit precision ("1e999",
      30+ digit numbers) are rejected with "Amount is too large to
      process" instead of raising InvalidOperation out of the validator,
      and sub-cent values that round to $0.00 are rejected up front with
      "Minimum amount is $0.01" instead of being mislabeled by the
      Customer layer as "must be greater than zero".
    - Customer.deposit/withdraw guard their arithmetic against the same
      quantize overflow, so no money math can ever raise out of the
      domain layer.
    - new TRANSACTION_TYPES constant: the one tuple the service layer's
      type check and the GUI's radio row are both built from.

v1.4.0 changes (input limits - PDS section 5 + professor's $10k note):
    - MAX_TRANSACTION_AMOUNT caps any single deposit/withdrawal/initial
      deposit; parse_positive_amount accepts an optional `maximum` so the
      same validator enforces it everywhere.
    - REPORTING_THRESHOLD ($10,000.00): a transaction at or above this
      amount is flagged as requiring a Currency Transaction Report (CTR).
      is_reportable() is the single pure predicate both layers share.
    - format_money() is the one place money is rendered for humans, so
      error messages and the CTR note read identically across the app.
"""

__version__ = "1.4.0"

from decimal import Decimal, InvalidOperation

# ------------------------- Project constants (PDS section 7) -------------------------
STARTING_ACCOUNT_NUMBER = 1000        # Account ID issued to the very first account
ACCOUNT_FILE_NAME = "accounts.txt"    # One record per line: number,lastname,firstname,middlename,balance
LOG_FILE_NAME = "transactions.txt"    # Audit entries: number,amount,type,balance,timestamp
DEFAULT_ACCOUNT_TYPE = "Checking"     # Only account type supported right now
ACCOUNT_TYPES = (DEFAULT_ACCOUNT_TYPE,)  # Radio buttons are built from this tuple

# NOTABLE (v1.3.1): the only transaction directions the app accepts - the
# service layer's type check and the GUI's Deposit/Withdrawal radios are
# both built from this tuple so the two can never drift apart.
TRANSACTION_TYPES = ("Deposit", "Withdrawal")

# NOTABLE: every money value in the app is a Decimal quantized to this -
# the single source of truth for "two decimal places, always".
MONEY_QUANTUM = Decimal("0.01")

# ------------------------- Input limits (v1.4.0) -------------------------
# NOTABLE (v1.4.0): the largest single amount the app will accept. This is
# the "reasonable input limit" from the assignment - no single deposit or
# withdrawal may exceed it, so a typo like 100000 cannot silently move a
# life-changing sum through the file layer.
MAX_TRANSACTION_AMOUNT = Decimal("10000.00")

# NOTABLE (v1.4.0): at or above this amount a Currency Transaction Report
# (CTR) is required. The value matches MAX_TRANSACTION_AMOUNT on purpose:
# a single transaction may be at most $10,000, and hitting that ceiling is
# exactly the event that must be reported.
REPORTING_THRESHOLD = Decimal("10000.00")

# NOTABLE (v1.4.0): the exact note appended to any result that needs a CTR.
# It is a constant, not a literal, so the service, the controller, and the
# tests all agree on the one string that means "reporting process required".
CTR_NOTE = " | Currency Transaction Report (CTR) required"


def as_money(value):
    """Coerce str/int/Decimal into a 2-place Decimal (never float math)."""
    return Decimal(str(value)).quantize(MONEY_QUANTUM)


def format_money(value):
    """Render a money value as e.g. $10,000.00 - the one human format used
    in every error message and the CTR note."""
    return f"${as_money(value):,.2f}"


def exceeds_transaction_limit(amount):
    """True when a single amount is over MAX_TRANSACTION_AMOUNT."""
    return as_money(amount) > MAX_TRANSACTION_AMOUNT


def is_reportable(amount):
    """True when an amount requires a Currency Transaction Report (CTR)."""
    return as_money(amount) >= REPORTING_THRESHOLD


class Customer:
    """One bank customer: identity plus a running balance, with the
    deposit/withdrawal rules from PDS sections 5 and 9."""

    def __init__(self, first_name, middle_name, last_name, account_number,
                 current_balance, account_type=DEFAULT_ACCOUNT_TYPE):
        self.first_name = first_name
        self.middle_name = middle_name
        self.last_name = last_name
        self.account_number = account_number
        self.account_type = account_type
        self.current_balance = as_money(current_balance)

    # NOTABLE: full_name is a computed property, never stored - the PDS keeps
    # names split into components so files stay searchable field-by-field.
    # v1.3: blank parts are skipped so a missing middle name never renders a
    # double space ("Ann Lee", not "Ann  Lee").
    @property
    def full_name(self):
        return " ".join(name_part for name_part in
                        (self.first_name, self.middle_name, self.last_name)
                        if name_part)

    def deposit(self, amount):
        """Add a strictly positive amount to the balance.
        Returns (success: bool, message: str) so callers can report results."""
        if amount <= 0:
            return False, "Amount must be greater than zero"
        try:
            new_balance = (self.current_balance + as_money(amount)).quantize(MONEY_QUANTUM)
        except InvalidOperation:
            # NOTABLE (v1.3.1): a sum past the decimal context's 28-digit
            # limit would raise - reject instead of crashing the caller.
            return False, "Amount is too large to process"
        self.current_balance = new_balance
        return True, f"Deposit of ${amount:.2f} completed"

    def withdraw(self, amount):
        """Subtract a strictly positive amount when funds allow.
        Returns (success: bool, message: str) so callers can report results."""
        if amount <= 0:
            return False, "Amount must be greater than zero"
        if amount > self.current_balance:
            return False, "Insufficient funds available"
        try:
            new_balance = (self.current_balance - as_money(amount)).quantize(MONEY_QUANTUM)
        except InvalidOperation:
            # NOTABLE (v1.3.1): defensive twin of deposit's overflow guard -
            # unreachable through the validated call path today, but the
            # domain layer never trusts its inputs enough to raise.
            return False, "Amount is too large to process"
        self.current_balance = new_balance
        return True, f"Withdrawal of ${amount:.2f} completed"


def is_valid_name(name_text):
    """True when a name field is non-blank and alphabetic only (PDS section 8)."""
    cleaned_name = (name_text or "").strip()
    return bool(cleaned_name) and cleaned_name.isalpha()


def is_valid_optional_name(name_text):
    """True when a name field is blank OR alphabetic (v1.3: the middle name
    is optional - blank passes, but anything typed must still be letters)."""
    cleaned_name = (name_text or "").strip()
    return not cleaned_name or cleaned_name.isalpha()


def parse_positive_amount(amount_text, maximum=None):
    """Convert text into a positive Decimal money value.

    NOTABLE: single validator reused by initial deposits, deposits, and
    withdrawals so every numeric field obeys the same rules. Decimal
    parsing also rejects NaN/Infinity strings that float() would accept.
    v1.4.0: pass `maximum` (a Decimal) to also enforce the single-amount
    ceiling; the caller supplies the rule, the validator enforces it.
    Returns (value, None) on success or (None, error_message) on failure.
    """
    cleaned_text = str(amount_text).strip()
    if not cleaned_text:
        return None, "Please enter numeric values only"
    try:
        amount_value = Decimal(cleaned_text)
    except InvalidOperation:
        return None, "Please enter numeric values only"
    if not amount_value.is_finite():
        return None, "Please enter numeric values only"  # rejects "NaN" / "Infinity"
    if amount_value <= 0:
        return None, "Amount must be greater than zero"
    try:
        money_value = amount_value.quantize(MONEY_QUANTUM)
    except InvalidOperation:
        # NOTABLE (v1.3.1): "1e999" or a 30+ digit number is finite and
        # positive, but quantizing it blows past the decimal context's
        # 28-digit precision - reject instead of raising out of the
        # validator into a GUI callback.
        return None, "Amount is too large to process"
    if money_value <= 0:
        # NOTABLE (v1.3.1): sub-cent input ("0.001") passes the positive
        # check but rounds to $0.00 - a silent no-op transaction. Reject
        # it here with the real reason instead of letting the Customer
        # layer mislabel it "must be greater than zero".
        return None, "Minimum amount is $0.01"
    if maximum is not None and money_value > maximum:
        # NOTABLE (v1.4.0): the single-amount ceiling - checked after
        # quantization so a value that rounds up to the limit is judged
        # on what will actually be stored.
        return None, (f"Amount exceeds the maximum transaction limit of "
                      f"{format_money(maximum)}")
    return money_value, None


# ------------------------- Convenience aliases (v1.4.0) -------------------------
def describe_reporting(amount):
    """Human note appended to a result when an amount needs a CTR, else "".

    NOTABLE: the service layer and its tests share this exact string, so the
    "$10,000 triggers a reporting process" rule lives in one place.
    """
    if is_reportable(amount):
        return CTR_NOTE
    return ""
```

### bank_store.py

```python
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
```

### bank_controller.py

```python
"""
SimpleBankOrderly - Presentation controller module.
Version: 1.4.0

The testability layer added in v1.4.0. Everything the "Update / Clear /
Reset / Create" buttons actually DO now lives here as plain Python over a
plain `FormState` dataclass - no tkinter, no messagebox, no datetime.now()
called directly. The tkinter module (bank_gui.py) became a passive view:
it renders FormState into widgets and forwards button clicks into this
controller, then shows whatever ViewUpdate the controller returns.

This is the Model-View-Presenter "passive view" split:
    customer.py        -> domain (money math, validation)
    bank_store.py      -> persistence + service
    bank_controller.py -> THIS module: screen logic + form state (headless)
    bank_gui.py        -> widgets only

Why this is testable:
    - `FormState` is a dataclass, so a test can build one and assert on
      attributes instead of reaching through tk.StringVar.
    - The controller takes an injected `bank_service` and `clock`, so a
      fake service and frozen clock make every action deterministic.
    - Dialogs are not opened here - the controller RETURNS `ViewUpdate.error`
      / `.info`, and only the view decides how to show them.

Pure helpers that used to live in bank_gui.py (new_blank_form,
clear_transaction_fields, reset_form_fields, resolve_widget_states,
format_history_line) moved here so they import cleanly on a headless box;
bank_gui re-exports them for backwards compatibility.
"""

__version__ = "1.4.0"

from dataclasses import dataclass, replace
from datetime import datetime

from bank_store import TIMESTAMP_FORMAT
from customer import CTR_NOTE, TRANSACTION_TYPES

# ------------------------- User-mode constants -------------------------
EXISTING_USER_MODE = "Existing User"
NEW_USER_MODE = "New User"
USER_MODES = (EXISTING_USER_MODE, NEW_USER_MODE)

# NOTABLE: the free-text fields Reset blanks, in one place. `user_mode` and
# `transaction_type` are deliberately NOT here - they are radios with a
# meaningful default (Existing User / Deposit) rather than a blank state, so
# Reset returns them to those defaults instead. Tests iterate this tuple
# rather than hardcoding field names.
FORM_FIELD_NAMES = ("first_name", "middle_name", "last_name",
                    "account_number", "current_balance", "transaction_amount")


# ------------------------- Form state (replaces tk.StringVars) -------------------------
@dataclass
class FormState:
    """The main window's form as plain data.

    NOTABLE: `loaded_account_number` is deliberately NOT a form field - it
    tracks which real account (if any) is loaded, so a draft initial deposit
    typed in New User mode is never mistaken for a real balance.
    """

    user_mode: str = EXISTING_USER_MODE
    first_name: str = ""
    middle_name: str = ""
    last_name: str = ""
    account_number: str = ""
    current_balance: str = ""
    transaction_type: str = TRANSACTION_TYPES[0]
    transaction_amount: str = ""
    loaded_account_number: int | None = None


@dataclass
class ViewUpdate:
    """What the view should do after a controller action.

    history_line -> append to the History pane (None means "nothing to add")
    error        -> show an error dialog (None means "no error")
    info         -> show an info dialog (None means "stay quiet")
    All fields default to None, so a no-op action returns a bare ViewUpdate().
    """

    history_line: str | None = None
    error: str | None = None
    info: str | None = None


# ------------------------- Pure form helpers -------------------------
def new_blank_form():
    """Blank form template used by the Reset button."""
    return FormState()


def clear_transaction_fields(form):
    """Clear button: blank only the transaction amount field."""
    return replace(form, transaction_amount="")


def reset_form_fields(form):
    """Reset button: blank every field (including user mode) for a new customer."""
    return new_blank_form()


def resolve_widget_states(user_mode):
    """Pure mapping from the Customer Status radio to widget states.

    New User     -> balance editable, Create button on, transactions off
    Existing User -> balance readonly display, Create button off,
                     transactions on
    """
    is_new_user = user_mode == NEW_USER_MODE
    return {
        "balance_editable": is_new_user,
        "create_button_enabled": is_new_user,
        "transaction_section_enabled": not is_new_user,
    }


def format_history_line(timestamp_text, transaction_type, amount_text, succeeded, message):
    """PDS section 4 output row: (DATE)-TRANSACTIONTYPE-AMOUNT-COMPLETED||FAILED."""
    status_text = "COMPLETED" if succeeded else "FAILED"
    cleaned_amount_text = amount_text.strip()
    displayed_amount = cleaned_amount_text if cleaned_amount_text else "0.00"
    return f"{timestamp_text}-{transaction_type}-{displayed_amount}-{status_text} | {message}"


def load_customer_into_form(form, customer):
    """Return a FormState filled from a real Customer.

    NOTABLE: loading a real account always lands the form in Existing User
    mode with the balance shown as a readonly display, and records the
    loaded account number so the mode rule never blanks a real balance.
    """
    return replace(
        form,
        user_mode=EXISTING_USER_MODE,
        first_name=customer.first_name,
        middle_name=customer.middle_name,
        last_name=customer.last_name,
        account_number=str(customer.account_number),
        current_balance=f"{customer.current_balance:.2f}",
        loaded_account_number=customer.account_number,
    )


# ------------------------- The controller -------------------------
class BankFormController:
    """Button logic for the main window, independent of any toolkit.

    Each intent method mutates `self.state` and returns a `ViewUpdate`. The
    view calls `widget_states()` after every action to re-apply the mode
    rules, so New/Existing behaviour lives in exactly one place.
    """

    def __init__(self, bank_service, clock=datetime.now, state=None):
        self.bank_service = bank_service
        self.clock = clock
        self.state = state or new_blank_form()

    def widget_states(self):
        """The enabled/editable flags the view should apply right now."""
        return resolve_widget_states(self.state.user_mode)

    def set_user_mode(self, user_mode):
        """Customer Status radio changed (click or programmatic flip)."""
        self.state.user_mode = user_mode
        if (user_mode == EXISTING_USER_MODE
                and self.state.loaded_account_number is None):
            # a draft initial deposit is not a real balance - blank it
            self.state.current_balance = ""
        return ViewUpdate()

    def clear_amount(self):
        """Clear button: blank the amount field only."""
        self.state = clear_transaction_fields(self.state)
        return ViewUpdate()

    def reset(self):
        """Reset button: blank every field and return to Existing User mode."""
        self.state = reset_form_fields(self.state)
        return ViewUpdate()

    def load_customer(self, customer):
        """Fill the form from a lookup result or a freshly created account."""
        self.state = load_customer_into_form(self.state, customer)
        return ViewUpdate()

    def update_transaction(self):
        """Update button: one deposit OR one withdrawal, then clear the amount."""
        attempted_amount_text = self.state.transaction_amount
        transaction_type = self.state.transaction_type
        succeeded, result_message, customer = self.bank_service.process_transaction(
            self.state.account_number, transaction_type, attempted_amount_text)

        timestamp_text = self.clock().strftime(TIMESTAMP_FORMAT)
        history_line = format_history_line(timestamp_text, transaction_type,
                                           attempted_amount_text, succeeded,
                                           result_message)

        # PDS section 9: the amount is cleared after every attempt.
        self.state = clear_transaction_fields(self.state)
        if not succeeded:
            return ViewUpdate(history_line=history_line, error=result_message)

        self.state.current_balance = f"{customer.current_balance:.2f}"
        # v1.4.0: surface the CTR reporting process to the user, but only
        # when the service says a report was triggered.
        info = result_message if CTR_NOTE in result_message else None
        return ViewUpdate(history_line=history_line, info=info)

    def create_inline_account(self):
        """New User mode: create the account from the form, KEEP the typed
        data, and flip to Existing User so transactions unlock."""
        new_customer, result_message = self.bank_service.create_account(
            self.state.first_name, self.state.middle_name, self.state.last_name,
            self.state.current_balance)
        if new_customer is None:
            # stay in New User mode; fields kept so the user can fix them
            return ViewUpdate(error=result_message)
        self.state = load_customer_into_form(self.state, new_customer)
        return ViewUpdate(info=result_message)
```

### bank_gui.py

```python
"""
SimpleBankOrderly - tkinter GUI module.
Version: 1.4.0

Windows:
    Main window          - Customer Status radios (Existing User / New User,
                           v1.2) govern the Customer Information section:
                           New User makes the balance field an editable
                           Initial Deposit, adds a Create Account button, and
                           greys out the transaction section (type radios,
                           Amount field, Update button). Creating the account
                           keeps all the typed data and auto-flips back to
                           Existing User, unlocking transactions. Existing
                           User shows the balance as a readonly display fed
                           by lookup/creation/update.
    Account Creation     - separate Toplevel window with the name fields,
                           initial deposit, and account type radio (kept from
                           the professor's original design; it shares the
                           same BankService.create_account as the inline path).
    Customer Lookup      - ranked Account-ID-or-Name search popup.
    Transaction History  - Account ID prompt popup showing log entries.

Theme: dark cloud blue (#4F587E) with lighter accent widgets - every
window reads from the THEME dict so all four stay cohesive. Radios render
as button-style toggles (v1.2) so the selected state is unmistakable.
v1.2.1: the hover highlight is darkened (#5E6A99) instead of lightened, so
hovered buttons keep readable light-on-dark text.
v1.3: middle name is optional (deliberate PDS section 8 deviation) - the
labels say "(optional)" and the rule itself lives in
BankService.create_account, so every creation path gets it for free.
v1.3.1 (logic-audit fixes): the transaction type radios get an explicit
initial refresh_toggle_radiobutton_look() call (the trace only fires on
writes AFTER registration, so the default-selected Deposit toggle used
to render light-text-on-light-selectcolor on first paint); the history
timestamp uses bank_store.TIMESTAMP_FORMAT and the type radios and
their defaults are built from customer.TRANSACTION_TYPES instead of
duplicated literals; amount validation edge cases ("1e999", sub-cent)
are hardened in customer.py v1.3.1 so no input can raise out of a
button callback.

v1.4.0 (testability pass): SimpleBankApp is now a PASSIVE VIEW over
BankFormController (bank_controller.py). The StringVars are only a widget
projection of controller.state - all button logic, the New/Existing mode
rules, timestamping, and error decisions live in the controller and are
unit-tested headless. The pure form helpers that used to live in this file
(FORM_FIELD_NAMES, new_blank_form, clear_transaction_fields,
reset_form_fields, resolve_widget_states, format_history_line) moved to
bank_controller and are re-imported here for backwards compatibility.

NOTABLE: tkinter is imported inside a try/except so this module can still be
imported on machines without tkinter (lets the headless test runner reuse the
pure form helpers re-exported below). The GUI itself only starts from main().
"""

__version__ = "1.4.0"

from bank_controller import (EXISTING_USER_MODE, FORM_FIELD_NAMES,
                             NEW_USER_MODE, USER_MODES, BankFormController,
                             clear_transaction_fields, format_history_line,
                             new_blank_form, reset_form_fields,
                             resolve_widget_states)
from bank_store import BankService
from customer import ACCOUNT_TYPES, DEFAULT_ACCOUNT_TYPE, TRANSACTION_TYPES

try:
    import tkinter as tk
    from tkinter import messagebox, scrolledtext
    TKINTER_AVAILABLE = True
except ImportError:  # headless machine: helpers above still work
    TKINTER_AVAILABLE = False

# ------------------------- Theme: dark cloud blue -------------------------
# NOTABLE: THEME is the single source of color truth for all four windows.
THEME = {
    "base": "#4F587E",           # dark cloud blue - window/frame background
    "accent": "#7B87AE",         # lighter accent - buttons
    "accent_active": "#5E6A99",  # v1.2.1: hover shade DARKER than the resting button so light text keeps contrast
    "field_bg": "#E9EBF5",       # light entry/listbox background
    "field_text": "#23283B",     # dark text inside entries
    "text": "#E7EAF4",           # light label text on the dark background
    "pane": "#3A4262",           # darker results/history pane background
    "muted_text": "#9BA3BF",     # v1.2: greyed-out label and disabled text
    "muted_field_bg": "#C7CCDE", # v1.2: disabled entry background
}

# ------------------------- Re-exported user-mode values and form helpers -------------------------
# NOTABLE (v1.4.0): EXISTING_USER_MODE, NEW_USER_MODE, USER_MODES,
# FORM_FIELD_NAMES and the pure form helpers now live in bank_controller and
# are imported at the top of this file. They are intentionally NOT redefined
# here - the import above is the re-export, so existing callers/tests that do
# `from bank_gui import resolve_widget_states` keep working unchanged.

# ------------------------- Themed widget factories (reusable across windows) -------------------------
def make_styled_label(parent_window, label_text):
    """Light text label for the dark cloud blue background."""
    return tk.Label(parent_window, text=label_text,
                    bg=THEME["base"], fg=THEME["text"])


def make_styled_entry(parent_window, textvariable=None, width=22, readonly=False):
    """Light entry field with dark text; readonly and disabled keep the look."""
    return tk.Entry(parent_window, textvariable=textvariable, width=width,
                    bg=THEME["field_bg"], fg=THEME["field_text"],
                    readonlybackground=THEME["field_bg"],
                    disabledbackground=THEME["muted_field_bg"],
                    disabledforeground=THEME["muted_text"],
                    insertbackground=THEME["field_text"],
                    relief="flat", highlightthickness=1,
                    highlightbackground=THEME["pane"],
                    state="readonly" if readonly else "normal")


def make_styled_button(parent_window, button_text, button_command, width=None):
    """Lighter accent button so widgets pop against the dark base."""
    return tk.Button(parent_window, text=button_text, command=button_command,
                     width=width, bg=THEME["accent"], fg=THEME["text"],
                     activebackground=THEME["accent_active"],
                     activeforeground=THEME["text"],
                     disabledforeground=THEME["muted_text"],
                     relief="flat", bd=2, padx=10, pady=3, cursor="hand2")


def set_button_enabled(button_widget, enabled):
    """Enable a themed button or sink it into the greyed 'off' look (v1.2)."""
    if enabled:
        button_widget.configure(state="normal", bg=THEME["accent"])
    else:
        button_widget.configure(state="disabled", bg=THEME["pane"])


def make_toggle_radiobutton(parent_window, radio_text, textvariable, radio_value):
    """Button-style radio (v1.2 fix for invisible selection): selected shows
    as a light 'pressed' button; unselected stays dark with light text."""
    return tk.Radiobutton(parent_window, text=radio_text, variable=textvariable,
                          value=radio_value, indicatoron=0, relief="flat", bd=1,
                          bg=THEME["base"], fg=THEME["text"],
                          selectcolor=THEME["field_bg"],
                          activebackground=THEME["accent_active"],
                          activeforeground=THEME["text"],
                          disabledforeground=THEME["muted_text"],
                          padx=10, pady=2, cursor="hand2")


def refresh_toggle_radiobutton_look(radio_widgets, textvariable):
    """Recolor toggle radios so the selected one reads as pressed (dark text
    on the light selected background).

    NOTABLE: call after ANY variable change - traces fire on programmatic
    set() too, unlike a radio's command= which only fires on real clicks.
    The auto-flip after inline account creation depends on this.
    """
    for radio_widget in radio_widgets:
        is_selected = textvariable.get() == str(radio_widget.cget("value"))
        radio_widget.configure(fg=THEME["field_text"] if is_selected else THEME["text"])


def make_styled_labelframe(parent_window, frame_text):
    """Dark labelframe with light caption text."""
    return tk.LabelFrame(parent_window, text=frame_text, padx=10, pady=8,
                         bg=THEME["base"], fg=THEME["text"], bd=2)


class CustomerLookupDialog:
    """Side menu lookup popup: search by Account ID OR Name.

    Results are ranked best-match-first; double-click (or Load Account)
    fills the main form. When both fields are filled, Account ID wins
    because it is the strongest identifier.
    """

    def __init__(self, parent_window, bank_service, on_account_selected):
        self.bank_service = bank_service
        self.on_account_selected = on_account_selected
        self.ranked_matches = []  # [(customer, match_score)] from the last search

        self.lookup_window = tk.Toplevel(parent_window)
        self.lookup_window.title("SimpleBankOrderly - Customer Lookup")
        self.lookup_window.configure(bg=THEME["base"])
        self.lookup_window.grab_set()  # modal - main window waits
        self.lookup_window.minsize(width=380, height=360)

        self.account_id_var = tk.StringVar()
        self.name_var = tk.StringVar()

        search_frame = make_styled_labelframe(self.lookup_window, "Search")
        search_frame.pack(padx=10, pady=10, fill="x")
        make_styled_label(search_frame, "Account ID:").grid(row=0, column=0, sticky="w", pady=2)
        account_id_entry = make_styled_entry(search_frame, self.account_id_var)
        account_id_entry.grid(row=0, column=1, pady=2, padx=4)
        make_styled_label(search_frame, "Name:").grid(row=1, column=0, sticky="w", pady=2)
        name_entry = make_styled_entry(search_frame, self.name_var)
        name_entry.grid(row=1, column=1, pady=2, padx=4)
        # Enter in either field runs the search
        account_id_entry.bind("<Return>", lambda key_event: self._on_search())
        name_entry.bind("<Return>", lambda key_event: self._on_search())

        button_frame = tk.Frame(self.lookup_window, bg=THEME["base"])
        button_frame.pack(pady=4)
        make_styled_button(button_frame, "Search", self._on_search, width=12).pack(side="left", padx=6)
        make_styled_button(button_frame, "Load Account", self._on_load_selected, width=12).pack(side="left", padx=6)
        make_styled_button(button_frame, "Close", self.lookup_window.destroy, width=12).pack(side="left", padx=6)

        results_frame = make_styled_labelframe(self.lookup_window, "Results (best match first)")
        results_frame.pack(padx=10, pady=10, fill="both", expand=True)
        self.results_listbox = tk.Listbox(results_frame, height=8,
                                          bg=THEME["field_bg"], fg=THEME["field_text"],
                                          selectbackground=THEME["accent"],
                                          selectforeground=THEME["text"],
                                          relief="flat", highlightthickness=1,
                                          highlightbackground=THEME["pane"])
        self.results_listbox.pack(fill="both", expand=True)
        self.results_listbox.bind("<Double-1>", lambda mouse_event: self._on_load_selected())
        make_styled_label(results_frame,
                          "Double-click a result to load it into the main form.").pack(anchor="w")
        self._set_results_message("Enter an Account ID or a Name, then press Search.")

    def _on_search(self):
        """Account ID wins when both fields are filled (user's decision)."""
        account_id_text = self.account_id_var.get().strip()
        name_text = self.name_var.get().strip()
        if account_id_text:
            query_text = account_id_text
        elif name_text:
            query_text = name_text
        else:
            self._set_results_message("Enter an Account ID or a Name to search.")
            return
        self.ranked_matches = self.bank_service.search_accounts(query_text)
        self.results_listbox.delete(0, "end")
        if not self.ranked_matches:
            self._set_results_message("No matching accounts found.")
            return
        for customer, match_score in self.ranked_matches:
            result_row = (f"{customer.account_number}  |  {customer.full_name}"
                          f"  |  ${customer.current_balance:.2f}")
            self.results_listbox.insert("end", result_row)

    def _on_load_selected(self):
        selected_indexes = self.results_listbox.curselection()
        if not selected_indexes or not self.ranked_matches:
            messagebox.showinfo("Customer Lookup",
                                "Search first, then select a result to load.",
                                parent=self.lookup_window)
            return
        selected_customer, _match_score = self.ranked_matches[selected_indexes[0]]
        if self.on_account_selected:
            self.on_account_selected(selected_customer)
        self.lookup_window.destroy()

    def _set_results_message(self, message_text):
        self.results_listbox.delete(0, "end")
        self.results_listbox.insert("end", message_text)


class TransactionHistoryDialog:
    """Side menu history popup: prompt for Account ID, then show
    that account's log entries inside this popup."""

    def __init__(self, parent_window, bank_service):
        self.bank_service = bank_service

        self.history_window = tk.Toplevel(parent_window)
        self.history_window.title("SimpleBankOrderly - Transaction History")
        self.history_window.configure(bg=THEME["base"])
        self.history_window.grab_set()  # modal - main window waits
        self.history_window.minsize(width=480, height=380)

        self.account_id_var = tk.StringVar()

        prompt_frame = make_styled_labelframe(self.history_window, "Account")
        prompt_frame.pack(padx=10, pady=10, fill="x")
        make_styled_label(prompt_frame, "Account ID:").grid(row=0, column=0, sticky="w", pady=2)
        account_id_entry = make_styled_entry(prompt_frame, self.account_id_var)
        account_id_entry.grid(row=0, column=1, pady=2, padx=4)
        account_id_entry.bind("<Return>", lambda key_event: self._on_show_history())
        account_id_entry.focus_set()

        button_frame = tk.Frame(self.history_window, bg=THEME["base"])
        button_frame.pack(pady=4)
        make_styled_button(button_frame, "Show History", self._on_show_history,
                           width=14).pack(side="left", padx=6)
        make_styled_button(button_frame, "Close", self.history_window.destroy,
                           width=14).pack(side="left", padx=6)

        results_frame = make_styled_labelframe(self.history_window, "Transaction History")
        results_frame.pack(padx=10, pady=10, fill="both", expand=True)
        self.history_text = scrolledtext.ScrolledText(
            results_frame, height=12, width=54, state="disabled",
            bg=THEME["pane"], fg=THEME["text"], relief="flat")
        self.history_text.pack(fill="both", expand=True)
        self._set_results_text("Enter an Account ID and press Show History.")

    def _on_show_history(self):
        customer = self.bank_service.lookup_account(self.account_id_var.get())
        if customer is None:
            self._set_results_text("Account ID not found.")
            return
        log_entries = self.bank_service.get_history(customer.account_number)
        if not log_entries:
            self._set_results_text(f"No transactions logged yet for account "
                                   f"{customer.account_number}.")
            return
        header_line = (f"--- {customer.full_name} | Account {customer.account_number}"
                       f" | ${customer.current_balance:.2f} ---")
        self.history_text.configure(state="normal")
        self.history_text.delete("1.0", "end")
        self.history_text.insert("end", header_line + "\n")
        for log_entry in log_entries:
            self.history_text.insert("end", log_entry + "\n")
        self.history_text.see("end")
        self.history_text.configure(state="disabled")

    def _set_results_text(self, message_text):
        self.history_text.configure(state="normal")
        self.history_text.delete("1.0", "end")
        self.history_text.insert("end", message_text + "\n")
        self.history_text.configure(state="disabled")


class AccountCreationWindow:
    """The separate account creation window (used less often than transactions)."""

    def __init__(self, parent_window, bank_service, on_account_created):
        self.bank_service = bank_service
        self.on_account_created = on_account_created

        self.creation_window = tk.Toplevel(parent_window)
        self.creation_window.title("SimpleBankOrderly - Account Creation")
        self.creation_window.configure(bg=THEME["base"])
        self.creation_window.grab_set()  # NOTABLE: modal - main window waits

        self.first_name_var = tk.StringVar()
        self.middle_name_var = tk.StringVar()
        self.last_name_var = tk.StringVar()
        self.initial_deposit_var = tk.StringVar()
        self.account_type_var = tk.StringVar(value=DEFAULT_ACCOUNT_TYPE)

        info_frame = make_styled_labelframe(self.creation_window, "New Customer Information")
        info_frame.pack(padx=10, pady=10, fill="both", expand=True)

        field_labels = (("First Name:", self.first_name_var),
                        ("Middle Name (optional):", self.middle_name_var),
                        ("Last Name:", self.last_name_var),
                        ("Initial Deposit ($):", self.initial_deposit_var))
        for row_index, (label_text, field_var) in enumerate(field_labels):
            make_styled_label(info_frame, label_text).grid(row=row_index, column=0,
                                                           sticky="w", pady=3)
            make_styled_entry(info_frame, field_var, width=24).grid(row=row_index,
                                                                    column=1, pady=3)

        # Account type radios are built from ACCOUNT_TYPES (only Checking for now)
        type_row_index = len(field_labels)
        make_styled_label(info_frame, "Account Type:").grid(row=type_row_index, column=0,
                                                            sticky="w", pady=3)
        self.account_type_radios = []
        for type_index, account_type in enumerate(ACCOUNT_TYPES):
            type_radio = make_toggle_radiobutton(info_frame, account_type,
                                                 self.account_type_var, account_type)
            type_radio.grid(row=type_row_index, column=1, sticky="w", padx=type_index * 10)
            self.account_type_radios.append(type_radio)
        refresh_toggle_radiobutton_look(self.account_type_radios, self.account_type_var)

        button_frame = tk.Frame(self.creation_window, bg=THEME["base"])
        button_frame.pack(pady=8)
        make_styled_button(button_frame, "Create Account", self._on_create,
                           width=14).pack(side="left", padx=6)
        make_styled_button(button_frame, "Close Window", self.creation_window.destroy,
                           width=14).pack(side="left", padx=6)

    def _on_create(self):
        new_customer, result_message = self.bank_service.create_account(
            self.first_name_var.get(), self.middle_name_var.get(),
            self.last_name_var.get(), self.initial_deposit_var.get(),
            self.account_type_var.get())
        if new_customer is None:
            messagebox.showerror("Account Creation Failed", result_message,
                                 parent=self.creation_window)
            return
        messagebox.showinfo("Account Created", result_message, parent=self.creation_window)
        if self.on_account_created:
            self.on_account_created(new_customer)
        self.creation_window.destroy()  # PDS section 9: close after creation


class SimpleBankApp:
    """Main window - a PASSIVE VIEW over BankFormController (v1.4.0).

    This class no longer makes decisions. Button handlers read the widgets
    into `controller.state`, call one controller intent method, push the
    resulting state back into the widgets, and show the ViewUpdate message
    if there is one. The mode rules, timestamping, and error branch all live
    in the controller and are tested headless.
    """

    def __init__(self, root_window, bank_service=None, controller=None):
        self.bank_service = bank_service or BankService()
        # NOTABLE (v1.4.0): a controller may be injected (tests/smoke runs);
        # otherwise we build one over the same service.
        self.controller = controller or BankFormController(self.bank_service)
        self.root_window = root_window
        self.root_window.title("SimpleBankOrderly - Main Window")
        self.root_window.configure(bg=THEME["base"])
        self.root_window.minsize(width=560, height=560)

        # StringVars are now just a projection of controller.state - they
        # exist so tkinter widgets have something to bind to.
        self.user_mode_var = tk.StringVar(value=self.controller.state.user_mode)
        self.first_name_var = tk.StringVar()
        self.middle_name_var = tk.StringVar()
        self.last_name_var = tk.StringVar()
        self.account_number_var = tk.StringVar()
        self.current_balance_var = tk.StringVar()
        self.transaction_type_var = tk.StringVar(value=self.controller.state.transaction_type)
        self.transaction_amount_var = tk.StringVar()  # the ONE amount field

        self._build_side_menu()
        self._build_main_area()

        # Traces fire on programmatic set() as well as clicks, so the mode
        # auto-flip after inline creation reapplies every widget state.
        self.user_mode_var.trace_add("write", lambda *_: self._on_user_mode_change())
        self.transaction_type_var.trace_add(
            "write", lambda *_: refresh_toggle_radiobutton_look(
                self.transaction_type_radios, self.transaction_type_var))
        self._on_user_mode_change()  # apply the default Existing User states
        # NOTABLE (v1.3.1): the trace above only fires on writes AFTER this
        # point, and transaction_type_var was born holding its default - so
        # the default-selected Deposit toggle needs this explicit call or it
        # renders light-text-on-light-selectcolor until the first click
        # (the creation window does the same after building its radios).
        refresh_toggle_radiobutton_look(self.transaction_type_radios,
                                        self.transaction_type_var)

        self._append_history_line("SimpleBankOrderly ready. accounts.txt and transactions.txt verified.")

    # ------------------------- Window construction -------------------------
    def _build_side_menu(self):
        """Left-side navigation (PDS section 11) plus Exit."""
        side_menu_frame = make_styled_labelframe(self.root_window, "Menu")
        side_menu_frame.pack(side="left", fill="y", padx=(8, 4), pady=8)

        menu_buttons = (("Create Account", self._on_open_creation_window),
                        ("Customer Lookup", self._on_lookup),
                        ("Transaction History", self._on_show_history))
        for button_text, button_command in menu_buttons:
            make_styled_button(side_menu_frame, button_text, button_command,
                               width=18).pack(pady=4)
        # NOTABLE: Exit lives with navigation, not beside the per-transaction
        # function buttons.
        make_styled_button(side_menu_frame, "Exit", self._on_exit,
                           width=18).pack(side="bottom", pady=4)

    def _build_main_area(self):
        main_frame = tk.Frame(self.root_window, bg=THEME["base"])
        main_frame.pack(side="left", fill="both", expand=True, padx=(4, 8), pady=8)

        self._build_customer_information_frame(main_frame)
        self._build_transaction_frame(main_frame)
        self._build_button_row(main_frame)
        self._build_history_frame(main_frame)

    def _build_customer_information_frame(self, main_frame):
        """Customer Information: status radios, name fields, balance, and the
        inline Create Account button (v1.2)."""
        customer_frame = make_styled_labelframe(main_frame, "Customer Information")
        customer_frame.pack(fill="x")

        # Row 0: the Existing User / New User mode toggles
        make_styled_label(customer_frame, "Customer Status:").grid(row=0, column=0,
                                                                   sticky="w", pady=2)
        self.user_mode_radios = []
        for column_index, mode_name in enumerate(USER_MODES):
            mode_radio = make_toggle_radiobutton(customer_frame, mode_name,
                                                 self.user_mode_var, mode_name)
            mode_radio.grid(row=0, column=1 + column_index, sticky="w", padx=(0, 8))
            self.user_mode_radios.append(mode_radio)

        # Rows 1-4: name components (PDS section 3 - names stay split;
        # v1.3: middle is optional, first/last stay required)
        info_fields = (("First Name:", self.first_name_var),
                       ("Middle Name (optional):", self.middle_name_var),
                       ("Last Name:", self.last_name_var),
                       ("Account Number:", self.account_number_var))
        for row_index, (label_text, field_var) in enumerate(info_fields, start=1):
            make_styled_label(customer_frame, label_text).grid(row=row_index, column=0,
                                                               sticky="w", pady=2)
            make_styled_entry(customer_frame, field_var, width=22).grid(row=row_index,
                                                                        column=1, pady=2)

        # Row 5: balance - editable Initial Deposit in New User mode, readonly
        # display in Existing User mode (label text follows the mode).
        self.balance_label = make_styled_label(customer_frame, "Current Balance ($):")
        self.balance_label.grid(row=5, column=0, sticky="w", pady=2)
        self.balance_entry = make_styled_entry(customer_frame, self.current_balance_var,
                                               width=22, readonly=True)
        self.balance_entry.grid(row=5, column=1, pady=2)

        # Row 6: the inline account creation button (New User mode only)
        self.create_account_button = make_styled_button(
            customer_frame, "Create Account", self._on_create_inline_account, width=18)
        self.create_account_button.grid(row=6, column=1, sticky="w", pady=(4, 2))

    def _build_transaction_frame(self, main_frame):
        """Transaction section: type toggles + the single Amount field."""
        self.transaction_frame = make_styled_labelframe(main_frame, "Transaction")
        self.transaction_frame.pack(fill="x", pady=8)

        self.transaction_type_label = make_styled_label(self.transaction_frame, "Type:")
        self.transaction_type_label.grid(row=0, column=0, sticky="w")
        self.transaction_type_radios = []
        for column_index, transaction_type in enumerate(TRANSACTION_TYPES):
            type_radio = make_toggle_radiobutton(self.transaction_frame, transaction_type,
                                                 self.transaction_type_var, transaction_type)
            type_radio.grid(row=0, column=1 + column_index, sticky="w", padx=(0, 8))
            self.transaction_type_radios.append(type_radio)

        self.amount_label = make_styled_label(self.transaction_frame, "Amount ($):")
        self.amount_label.grid(row=1, column=0, sticky="w", pady=4)
        self.amount_entry = make_styled_entry(self.transaction_frame,
                                              self.transaction_amount_var, width=16)
        self.amount_entry.grid(row=1, column=1, pady=4)

    def _build_button_row(self, main_frame):
        button_frame = tk.Frame(main_frame, bg=THEME["base"])
        button_frame.pack(fill="x", pady=4)
        # NOTABLE: Update is a transaction action, so it greys out with the
        # transaction section in New User mode; Clear/Reset are form-wide.
        self.update_button = make_styled_button(button_frame, "Update", self._on_update,
                                                width=10)
        self.update_button.pack(side="left", padx=6)
        make_styled_button(button_frame, "Clear", self._on_clear, width=10).pack(side="left", padx=6)
        make_styled_button(button_frame, "Reset", self._on_reset, width=10).pack(side="left", padx=6)

    def _build_history_frame(self, main_frame):
        history_frame = make_styled_labelframe(main_frame, "History")
        history_frame.pack(fill="both", expand=True, pady=(8, 0))
        self.history_text = scrolledtext.ScrolledText(
            history_frame, height=10, width=60, state="disabled",
            bg=THEME["pane"], fg=THEME["text"], relief="flat")
        self.history_text.pack(fill="both", expand=True)

    # ------------------------- Button handlers -------------------------
    def _on_open_creation_window(self):
        AccountCreationWindow(self.root_window, self.bank_service,
                              on_account_created=self._load_customer)

    def _on_lookup(self):
        """Side menu lookup: opens the ranked search popup."""
        CustomerLookupDialog(self.root_window, self.bank_service,
                             on_account_selected=self._load_customer)

    def _on_create_inline_account(self):
        """New User mode: delegate to the controller, then show its result."""
        self._read_form_into_state()
        update = self.controller.create_inline_account()
        self._write_state_into_form()
        if update.error:
            messagebox.showerror("Account Creation Failed", update.error,
                                 parent=self.root_window)
        elif update.info:
            messagebox.showinfo("Account Created", update.info, parent=self.root_window)

    def _on_user_mode_change(self):
        """Customer Status changed (click or programmatic flip): let the
        controller apply its rule, then re-render the widgets from state.

        NOTABLE: this does NOT call _write_state_into_form - that method sets
        user_mode_var, which would re-fire this very trace and recurse. The
        only state field set_user_mode can change is current_balance, so it is
        the only one refreshed here.
        """
        self.controller.set_user_mode(self.user_mode_var.get())
        self.current_balance_var.set(self.controller.state.current_balance)
        self._apply_widget_states()
        refresh_toggle_radiobutton_look(self.user_mode_radios, self.user_mode_var)

    def _apply_widget_states(self):
        """Render the controller's pure mode rules onto the widgets."""
        widget_states = self.controller.widget_states()
        if widget_states["balance_editable"]:
            self.balance_label.configure(text="Initial Deposit ($):")
            self.balance_entry.configure(state="normal")
        else:
            self.balance_label.configure(text="Current Balance ($):")
            self.balance_entry.configure(state="readonly")
        set_button_enabled(self.create_account_button,
                           widget_states["create_button_enabled"])
        self._set_transaction_section_enabled(
            widget_states["transaction_section_enabled"])

    def _set_transaction_section_enabled(self, enabled):
        """Grey out or restore the transaction section (v1.2): type radios,
        Amount field, and the Update button. Clear/Reset and the side menu
        stay live - they are form-wide, not transactional."""
        section_state = "normal" if enabled else "disabled"
        for type_radio in self.transaction_type_radios:
            type_radio.configure(state=section_state)
        self.amount_entry.configure(state=section_state)
        set_button_enabled(self.update_button, enabled)
        caption_color = THEME["text"] if enabled else THEME["muted_text"]
        self.transaction_frame.configure(fg=caption_color)
        self.transaction_type_label.configure(fg=caption_color)
        self.amount_label.configure(fg=caption_color)

    def _on_update(self):
        """Update button: run the controller's transaction intent, then render."""
        self._read_form_into_state()
        update = self.controller.update_transaction()
        self._write_state_into_form()
        if update.history_line:
            self._append_history_line(update.history_line)
        if update.info:
            messagebox.showinfo("Transaction", update.info, parent=self.root_window)
        if update.error:
            messagebox.showerror("Transaction Failed", update.error,
                                 parent=self.root_window)

    def _on_clear(self):
        """Clear button: the amount field only."""
        self.controller.clear_amount()
        self._write_state_into_form()

    def _on_reset(self):
        """Reset button: every box cleared for the next customer, back to
        Existing User mode (v1.2)."""
        self.controller.reset()
        self._write_state_into_form()

    def _on_show_history(self):
        """Side menu history: opens the Account ID prompt popup."""
        TransactionHistoryDialog(self.root_window, self.bank_service)

    def _on_exit(self):
        self.root_window.destroy()  # every change is already saved to file

    # ------------------------- View <-> state sync (v1.4.0) -------------------------
    # NOTABLE: these two methods are the ONLY place the view touches the
    # controller's state, so the widget/state mapping is auditable in one spot.
    def _read_form_into_state(self):
        """Copy the widgets into controller.state before an intent call."""
        state = self.controller.state
        state.user_mode = self.user_mode_var.get()
        state.first_name = self.first_name_var.get()
        state.middle_name = self.middle_name_var.get()
        state.last_name = self.last_name_var.get()
        state.account_number = self.account_number_var.get()
        state.current_balance = self.current_balance_var.get()
        state.transaction_type = self.transaction_type_var.get()
        state.transaction_amount = self.transaction_amount_var.get()

    def _write_state_into_form(self):
        """Project controller.state back onto the widgets.

        NOTABLE: user_mode is set LAST - its trace re-applies the mode rules
        once every other field is already in place.
        """
        state = self.controller.state
        self.first_name_var.set(state.first_name)
        self.middle_name_var.set(state.middle_name)
        self.last_name_var.set(state.last_name)
        self.account_number_var.set(state.account_number)
        self.current_balance_var.set(state.current_balance)
        self.transaction_type_var.set(state.transaction_type)
        self.transaction_amount_var.set(state.transaction_amount)
        self.user_mode_var.set(state.user_mode)

    def _load_customer(self, customer):
        """Fill the form after a lookup search or any account creation."""
        self.controller.load_customer(customer)
        self._write_state_into_form()

    def _append_history_line(self, display_line):
        self.history_text.configure(state="normal")
        self.history_text.insert("end", display_line + "\n")
        self.history_text.see("end")
        self.history_text.configure(state="disabled")


def main():
    """Launch the app. Refuses politely when tkinter is missing."""
    if not TKINTER_AVAILABLE:
        raise SystemExit("tkinter is not available in this Python environment. "
                         "Use the project shell.nix (nix-shell) or another "
                         "Tk-enabled Python to run the GUI.")
    root_window = tk.Tk()
    SimpleBankApp(root_window)
    root_window.mainloop()


if __name__ == "__main__":
    main()
```

### test_bank.py

```python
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
```

***

## 3. Complete test results

### results.md (test log)

# SimpleBankOrderly - Test Results Log
Version: 1.4.0 | Latest run: 2026-09-22 | Runner: `pytest test_bank.py -v` (`python3 test_bank.py` also works) | **41/41 passed**

v1.4.0 is the assignment's testability rewrite. The old hand-rolled runner
(`main()` printing a table of `(bool, summary)` tuples and deleting the
repo's own data files) became a real pytest suite with fixtures, and the
main-window button logic moved out of tkinter into `bank_controller.py` so
it can be tested headless. Details:

- **pytest + fixtures + tmp_path.** Every test gets its own `BankHarness`
  (AccountStore/TransactionLog over `tmp_path`), so tests are isolated and
  the repo's `accounts.txt` / `transactions.txt` are never deleted or
  touched. The old order-coupled sequence (test 8 needing balances built by
  tests 4/6.5/7.5) is gone - each test sets up its own precondition.
- **Injected clock.** `TransactionLog`/`BankService` take `clock=datetime.now`
  and tests pass `FakeClock(2026-01-02 03:04:05)`, so log timestamps are
  asserted exactly rather than being whatever the wall clock said.
- **Passive-view GUI.** `SimpleBankApp` no longer makes decisions: handlers
  read widgets -> `BankFormController` -> write state -> show the returned
  `ViewUpdate`. The New/Existing mode rules, Clear/Reset, inline creation,
  timestamping, and error branch are all covered with no display.
- **Input limits (professor's $10k note).** `MAX_TRANSACTION_AMOUNT` caps a
  single amount at $10,000.00; `REPORTING_THRESHOLD` triggers a Currency
  Transaction Report note at exactly $10,000. Both are pure predicates in
  `customer.py` and are tested.
- **Edge cases called out.** Every call can now raise? No - tests 17/18/19
  prove `1e999`, `0.001`, and `$10,000.01` are clean rejections with the
  balance untouched and the attempt logged.

## v1.4.0 run - 2026-09-22 (latest, 41/41 passed)

| Test | Scenario | Expected | Actual | Pass |
|------|----------|----------|--------|------|
| 1 create_account_john | Create account (John, A, Doe, +$500) | ID 1000 written to accounts.txt | `1000,Doe,John,A,500.00` | PASS |
| 2 nonnumeric_deposit | "abc" in the amount field | Error + transaction blocked | "Please enter numeric values only"; balance 500.00 | PASS |
| 3 negative_withdrawal | Withdrawal of -$50 | Error + transaction blocked | "Amount must be greater than zero"; balance 500.00 | PASS |
| 4 deposit_100 | Deposit $100 into account 1000 | Balance reflects +$100 | 600.00 on file; log `1000,100.00,Deposit,600.00` | PASS |
| 5 overdraft | Withdraw $1000 from account 1000 (balance $600) | Insufficient funds | "Insufficient funds available"; balance 600.00 | PASS |
| 6 clear_button | Clear with "50" in the amount field | Amount cleared, others kept | amount ""; First Name "John" kept | PASS |
| 6.5 create_account_park | Create account (park, h, j, +$100) | Account 1001, balance 100 | `1001,j,park,h,100.00` | PASS |
| 7 reset_button | Reset a full form | Free-text fields blank, radios defaulted | 6 fields ""; user_mode Existing; type Deposit | PASS |
| 7.5 deposit_after_reset | Deposit $2000 into account 1001 | Processes normally | balance 2100.00; log `...,2000.00,Deposit,2100.00` | PASS |
| 8 decimal_precision | Deposit $0.10 then $0.20 into account 1000 | Exactly 600.30 | 600.30 on file (float->Decimal proof) | PASS |
| 9 invalid_name_on_creation | Name "J0hn" | Blocked, letters only | rejected; still only 1 record | PASS |
| 10 unknown_account | Transaction on account 9999 | Account ID not found | "Account ID not found" | PASS |
| 11 zero_deposit | $0 deposit | Blocked | "Amount must be greater than zero"; balance 500.00 | PASS |
| 12 search_by_last_name | Search "Doe" | Account 1000 ranked first | top 1000, score 80 | PASS |
| 13 search_by_id_and_first_name | Search "1001" and "park" | Account 1001 on top | 1001 score 100 / 1001 score 70 | PASS |
| 14 search_no_match | Search "zzz" and blank | Empty lists, no crash | both `[]` | PASS |
| 15 user_mode_widget_states | New/Existing mode mapping | New: editable+create; Existing: reverse | exact dicts match | PASS |
| 16 optional_middle_name | Create "Ann Lee" with blank middle | Empty middle field, no double space | `1002,Lee,Ann,,75.00`; `"Ann Lee"`; digits rejected | PASS |
| 17 huge_amount | "1e999" in the amount field | Clean "too large" rejection | "Amount is too large to process"; balance 500.00; attempt logged | PASS |
| 18 sub_cent_amount | "0.001" in the amount field | Clean "minimum $0.01" rejection | "Minimum amount is $0.01"; balance 500.00; attempt logged | PASS |
| 19 single_transaction_over_limit | Deposit "$10,000.01" | Blocked by the single-amount cap | "Amount exceeds the maximum transaction limit of $10,000.00"; logged | PASS |
| 20 reporting_threshold_triggers_ctr | Deposit exactly "$10,000" | Allowed + CTR note | balance 10500.00; message ends with the CTR note | PASS |
| 21 initial_deposit_over_limit | Create account with "$10,000.01" | Blocked | rejected; no record written | PASS |
| 22 initial_deposit_at_limit_reports | Create account with "$10,000" | Allowed + CTR note | balance 10000.00; CTR note in message | PASS |
| 23 injected_clock_is_used | Create an account with FakeClock | Exact frozen timestamp on file | log ends `2026-01-02 03:04:05` | PASS |
| 24 whitespace_amount_is_trimmed | Deposit `"  100  "` | Accepted as $100 | balance 600.00 | PASS |
| 25 withdraw_exact_balance_allowed | Withdraw the exact balance | Allowed | balance 0.00 | PASS |
| 26 case_insensitive_search | Search "dOe" | Matches like "Doe" | top match 1000 | PASS |
| 27 controller_update_transaction | Controller Update with $100 | History + balance + clear | `...-Deposit-100-COMPLETED`; balance "600.00"; amount "" | PASS |
| 28 controller_update_error | Controller Update with empty amount | Error + FAILED row | "Enter an amount before updating"; row ends FAILED | PASS |
| 29 controller_create_inline_account | Inline create (Ann Lee, $250) | Keeps data, flips mode | account "1000"; mode Existing; balance "250.00" | PASS |
| 30 controller_create_inline_account_error | Inline create with "J0hn" | Error, stay in New User | error returned; mode New User | PASS |
| 31 set_user_mode_blanks_draft_balance | Leave New User, no loaded account | Draft balance blanked | balance "" | PASS |
| 32 set_user_mode_keeps_loaded_balance | Flip modes with a loaded account | Real balance kept | balance "500.00" | PASS |
| 33 controller_clear_and_reset | Controller Clear then Reset | Clear targeted, Reset full | amount "" then all fields ""; loaded None | PASS |
| 34 controller_load_customer | Load a real customer | Form filled, Existing mode | account "1000"; balance "500.00"; loaded 1000 | PASS |
| 35 format_history_line | PDS section 4 row format | Exact string, blank amount -> 0.00 | matches | PASS |
| 36 parse_positive_amount_limit | Validator with a ceiling | At limit ok; over limit rejected | 10000.00 ok; 10000.01 "maximum" | PASS |
| 37 bank_gui_reexports_helpers | Old imports from bank_gui | Still resolve | modes/helpers equal bank_controller | PASS |
| 38 tests_write_to_tmp_not_repo | Isolation guarantee | Data files under tmp_path | account + log files in tmp_path | PASS |
| 39 gui_view_constructs | Real window over injected service | Builds, or SKIP headless | constructed; controller wired | PASS |

### v1.4.0 view-handler smoke test (run inside `nix-shell`, tkinter live)
Beyond the pytest suite, the refactored tkinter handlers were driven live with
`messagebox` stubbed: New-User draft balance blanks on flip to Existing while
names are kept; inline creation writes `1000,Ann,Lee,...`; Update deposits
$100 then $10,000 (CTR info popup) then rejects $10,000.01 (error popup);
Clear and Reset behave. All assertions passed. Dialog calls recorded:
`Account 1000 created for Ann Lee`, `Deposit of $10000.00 completed |
Currency Transaction Report (CTR) required`, `Amount exceeds the maximum
transaction limit of $10,000.00`.

### v1.3.1 changes (logic-audit fixes across the Python files)

Amounts too large to quantize within the decimal context's 28-digit
precision ("1e999", 30+ digit numbers) are now a clean "Amount is too large
to process" rejection instead of an uncaught InvalidOperation crashing the
button callback; sub-cent amounts ("0.001") that round to $0.00 are rejected
up front with "Minimum amount is $0.01" instead of being mislabeled "must be
greater than zero" by the Customer layer - and both failed attempts now land
in the transaction log; Customer.deposit/withdraw guard their arithmetic
against the same overflow; the GUI's transaction type radios get an explicit
initial styling call (the default-selected Deposit toggle used to render
light-text-on-light-selectcolor on first paint); TIMESTAMP_FORMAT and
TRANSACTION_TYPES are shared constants instead of duplicated literals
across modules.

## v1.3.1 run - 2026-09-18 18:32 (latest, 20/20 passed)

| Test Case | Input | Expected Result | Actual Result | Pass |
|-----------|-------|-----------------|---------------|------|
| 1 | Create account (John, A, Doe, +$500 initial) | Recorded in accounts.txt with ID 1000 | Account 1000 created; record `1000,Doe,John,A,500.00` | PASS |
| 2 | "abc" in the amount field | Error message + transaction blocked | "Please enter numeric values only"; balance stayed 500.00 | PASS |
| 3 | Withdrawal of -$50 | Error message + transaction blocked | "Amount must be greater than zero"; balance stayed 500.00 | PASS |
| 4 | Deposit $100 into account 1000 | Balance reflects +$100 | Balance 600.00 in accounts.txt; log `1000,100.00,Deposit,600.00` | PASS |
| 5 | Withdraw $1000 from account 1000 (balance $600) | Insufficient funds error | "Insufficient funds available"; balance stayed 600.00 | PASS |
| 6 | Clear button with 50 in the amount field | Amount field cleared, others kept | Amount field blank; First Name kept (Clear is targeted) | PASS |
| 6.5 | Create account (park, h, j, +$100 initial) | Account created, balance 100 | Account 1001 created; record `1001,j,park,h,100.00` | PASS |
| 7 | Reset button with a full form | All fields cleared for new customer | All 8 form fields blank (user_mode included) | PASS |
| 7.5 | After reset: deposit $2000 into account 1001 | Transaction processes normally | Balance 2100.00; log `1001,2000.00,Deposit,2100.00` | PASS |
| 8 | Extra: deposit $0.10 then $0.20 into account 1000 | Exactly 600.30 on file (Decimal precision) | File balance exactly 600.30 - the float->Decimal proof | PASS |
| 9 | Extra: create account with name "J0hn" | Blocked, letters only in names | "First and Last names are required (letters only)"; still only 2 records on file | PASS |
| 10 | Extra: transaction on account 9999 | Account ID not found | "Account ID not found" | PASS |
| 11 | Extra: $0 deposit | Blocked, positive values only | "Amount must be greater than zero"; balance stayed 600.30 | PASS |
| 12 | Extra: search "Doe" (lookup popup logic) | Account 1000 ranked first | Top match account 1000, score 80 (exact last name) | PASS |
| 13 | Extra: search "1001" and "park" | Account 1001 on top | "1001" -> account 1001 (score 100); "park" -> account 1001 (score 70) | PASS |
| 14 | Extra: search "zzz" and a blank query | Empty result lists, nothing crashes | Both queries returned empty lists | PASS |
| 15 | Extra: Customer Status mode mapping (v1.2) | New User greys transactions + enables Create; Existing reverses | New User -> balance editable, Create on, transactions off; Existing -> exact inverse | PASS |
| 16 | Extra: create account with NO middle name (v1.3) | Created with empty middle field; provided middles still letters-only | Account 1002 "Ann Lee" created; record `1002,Lee,Ann,,75.00`; search "Ann Lee" finds it; middle "X0" rejected | PASS |
| 17 | Extra: "1e999" in the amount field (v1.3.1) | Clean rejection, balance unchanged, attempt logged | "Amount is too large to process"; balance stayed 600.30; log `1000,0.00,Invalid Transaction,600.30` | PASS |
| 18 | Extra: "0.001" in the amount field (v1.3.1) | Clean rejection, balance unchanged, attempt logged | "Minimum amount is $0.01"; balance stayed 600.30; log `1000,0.00,Invalid Transaction,600.30` | PASS |

### Data file state after the v1.3.1 run
```
accounts.txt:                       transactions.txt (last entries):
1000,Doe,John,A,600.30              1002,75.00,Deposit,75.00,2026-09-18 18:32:05     (test 16)
1001,j,park,h,2100.00               1000,0.00,Invalid Transaction,600.30,18:32:05   (test 17 "1e999")
1002,Lee,Ann,,75.00                 1000,0.00,Invalid Transaction,600.30,18:32:05   (test 18 "0.001")
```

v1.3 change covered by that run: the middle name is now OPTIONAL (deliberate
PDS section 8 deviation) - First and Last stay required, a provided middle
must still be letters only, a blank middle stores an empty field in the
5-field record (`1002,Lee,Ann,,75.00`), and full_name collapses blank parts
("Ann Lee", never a double space). Labels say "Middle Name (optional):".
The nix-shell smoke test verified the path live: the GUI's inline creation
with a blank middle wrote `1003,Case,Smoke,,50.00` and the mode system
assertions all held.

## v1.3 run - 2026-09-18 17:12 (archived, 18/18 passed)

| Test Case | Input | Expected Result | Actual Result | Pass |
|-----------|-------|-----------------|---------------|------|
| 1 | Create account (John, A, Doe, +$500 initial) | Recorded in accounts.txt with ID 1000 | Account 1000 created; record `1000,Doe,John,A,500.00` | PASS |
| 2 | "abc" in the amount field | Error message + transaction blocked | "Please enter numeric values only"; balance stayed 500.00 | PASS |
| 3 | Withdrawal of -$50 | Error message + transaction blocked | "Amount must be greater than zero"; balance stayed 500.00 | PASS |
| 4 | Deposit $100 into account 1000 | Balance reflects +$100 | Balance 600.00 in accounts.txt; log `1000,100.00,Deposit,600.00` | PASS |
| 5 | Withdraw $1000 from account 1000 (balance $600) | Insufficient funds error | "Insufficient funds available"; balance stayed 600.00 | PASS |
| 6 | Clear button with 50 in the amount field | Amount field cleared, others kept | Amount field blank; First Name kept (Clear is targeted) | PASS |
| 6.5 | Create account (park, h, j, +$100 initial) | Account created, balance 100 | Account 1001 created; record `1001,j,park,h,100.00` | PASS |
| 7 | Reset button with a full form | All fields cleared for new customer | All 8 form fields blank (user_mode included) | PASS |
| 7.5 | After reset: deposit $2000 into account 1001 | Transaction processes normally | Balance 2100.00; log `1001,2000.00,Deposit,2100.00` | PASS |
| 8 | Extra: deposit $0.10 then $0.20 into account 1000 | Exactly 600.30 on file (Decimal precision) | File balance exactly 600.30 - the float->Decimal proof | PASS |
| 9 | Extra: create account with name "J0hn" | Blocked, letters only in names | "First and Last names are required (letters only)"; still only 2 records on file | PASS |
| 10 | Extra: transaction on account 9999 | Account ID not found | "Account ID not found" | PASS |
| 11 | Extra: $0 deposit | Blocked, positive values only | "Amount must be greater than zero"; balance stayed 600.30 | PASS |
| 12 | Extra: search "Doe" (lookup popup logic) | Account 1000 ranked first | Top match account 1000, score 80 (exact last name) | PASS |
| 13 | Extra: search "1001" and "park" | Account 1001 on top | "1001" -> account 1001 (score 100); "park" -> account 1001 (score 70) | PASS |
| 14 | Extra: search "zzz" and a blank query | Empty result lists, nothing crashes | Both queries returned empty lists | PASS |
| 15 | Extra: Customer Status mode mapping (v1.2) | New User greys transactions + enables Create; Existing reverses | New User -> balance editable, Create on, transactions off; Existing -> exact inverse | PASS |
| 16 | Extra: create account with NO middle name (v1.3) | Created with empty middle field; provided middles still letters-only | Account 1002 "Ann Lee" created; record `1002,Lee,Ann,,75.00`; search "Ann Lee" finds it; middle "X0" rejected ("Middle name is optional but must be letters only") | PASS |

### Data file state after the v1.3 run + smoke test
```
accounts.txt:                       transactions.txt (last entries):
1000,Doe,John,A,600.30              1002,75.00,Deposit,75.00,2026-09-18 17:12:44  (test 16)
1001,j,park,h,2100.00               1003,50.00,Deposit,50.00,2026-09-18 17:13:12  (smoke test,
1002,Lee,Ann,,75.00                     blank middle via inline creation)
1003,Case,Smoke,,50.00
```

## v1.2 run - 2026-09-18 16:12 (archived, 17/17 passed)

| Test Case | Input | Expected Result | Actual Result | Pass |
|-----------|-------|-----------------|---------------|------|
| 1 | Create account (John, A, Doe, +$500 initial) | Recorded in accounts.txt with ID 1000 | Account 1000 created; record `1000,Doe,John,A,500.00` | PASS |
| 2 | "abc" in the amount field | Error message + transaction blocked | "Please enter numeric values only"; balance stayed 500.00 | PASS |
| 3 | Withdrawal of -$50 | Error message + transaction blocked | "Amount must be greater than zero"; balance stayed 500.00 | PASS |
| 4 | Deposit $100 into account 1000 | Balance reflects +$100 | Balance 600.00 in accounts.txt; log `1000,100.00,Deposit,600.00` | PASS |
| 5 | Withdraw $1000 from account 1000 (balance $600) | Insufficient funds error | "Insufficient funds available"; balance stayed 600.00 | PASS |
| 6 | Clear button with 50 in the amount field | Amount field cleared, others kept | Amount field blank; First Name kept (Clear is targeted) | PASS |
| 6.5 | Create account (park, h, j, +$100 initial) | Account created, balance 100 | Account 1001 created; record `1001,j,park,h,100.00` | PASS |
| 7 | Reset button with a full form | All fields cleared for new customer | All 8 form fields blank (user_mode included, v1.2) | PASS |
| 7.5 | After reset: deposit $2000 into account 1001 | Transaction processes normally | Balance 2100.00; log `1001,2000.00,Deposit,2100.00` | PASS |
| 8 | Extra: deposit $0.10 then $0.20 into account 1000 | Exactly 600.30 on file (Decimal precision) | File balance exactly 600.30 the float->Decimal proof | PASS |
| 9 | Extra: create account with name "J0hn" | Blocked, letters only in names | "First, Middle, and Last names are required (letters only)"; still only 2 records on file | PASS |
| 10 | Extra: transaction on account 9999 | Account ID not found | "Account ID not found" | PASS |
| 11 | Extra: $0 deposit | Blocked, positive values only | "Amount must be greater than zero"; balance stayed 600.30 | PASS |
| 12 | Extra: search "Doe" (lookup popup logic) | Account 1000 ranked first | Top match account 1000, score 80 (exact last name) | PASS |
| 13 | Extra: search "1001" and "park" | Account 1001 on top | "1001" -> account 1001 (score 100); "park" -> account 1001 (score 70) | PASS |
| 14 | Extra: search "zzz" and a blank query | Empty result lists, nothing crashes | Both queries returned empty lists | PASS |
| 15 | Extra: Customer Status mode mapping (v1.2) | New User greys transactions + enables Create; Existing reverses | New User -> balance editable, Create on, transactions off; Existing -> exact inverse | PASS |

### Data file state after the v1.2 run + smoke test
```
accounts.txt:                       transactions.txt (last entry):
1000,Doe,John,A,600.30              1002,50.00,Deposit,50.00,2026-09-18 16:12:27
1001,j,park,h,2100.00               (the smoke test's inline-creation account)
1002,Case,Smoke,Test,50.00
```

### v1.2.1 visual patch hover highlight (2026-09-18)
THEME["accent_active"] changed #8D99C4 -> #5E6A99: hovered buttons and
toggle radios now go DARKER than their resting color (#7B87AE) instead of
lighter, so the light text (#E7EAF4) keeps contrast on hover. Visual-only,
no logic touched. Verification: suite re-run 17/17 passed; nix-shell smoke
test re-run OK (all windows construct, mode-system assertions hold).

## v1.1 run 2026-09-18 12:52 (archived, 16/16 passed)

| Test Case | Input | Expected Result | Actual Result | Pass |
|-----------|-------|-----------------|---------------|------|
| 1 | Create account (John, A, Doe, +$500 initial) | Recorded in accounts.txt with ID 1000 | Account 1000 created; record `1000,Doe,John,A,500.00` | PASS |
| 2 | "abc" in the amount field | Error message + transaction blocked | "Please enter numeric values only"; balance stayed 500.00 | PASS |
| 3 | Withdrawal of -$50 | Error message + transaction blocked | "Amount must be greater than zero"; balance stayed 500.00 | PASS |
| 4 | Deposit $100 into account 1000 | Balance reflects +$100 | Balance 600.00 in accounts.txt; log `1000,100.00,Deposit,600.00` | PASS |
| 5 | Withdraw $1000 from account 1000 (balance $600) | Insufficient funds error | "Insufficient funds available"; balance stayed 600.00 | PASS |
| 6 | Clear button with 50 in the amount field | Amount field cleared, others kept | Amount field blank; First Name kept (Clear is targeted) | PASS |
| 6.5 | Create account (park, h, j, +$100 initial) | Account created, balance 100 | Account 1001 created; record `1001,j,park,h,100.00` | PASS |
| 7 | Reset button with a full form | All fields cleared for new customer | All 7 form fields blank | PASS |
| 7.5 | After reset: deposit $2000 into account 1001 | Transaction processes normally | Balance 2100.00; log `1001,2000.00,Deposit,2100.00` | PASS |
| 8 | Extra: deposit $0.10 then $0.20 into account 1000 | Exactly 600.30 on file (Decimal precision) | File balance exactly 600.30 the float->Decimal proof (floats would drift to 600.3000000000001) | PASS |
| 9 | Extra: create account with name "J0hn" | Blocked, letters only in names | "First, Middle, and Last names are required (letters only)"; still only 2 records on file | PASS |
| 10 | Extra: transaction on account 9999 | Account ID not found | "Account ID not found" | PASS |
| 11 | Extra: $0 deposit | Blocked, positive values only | "Amount must be greater than zero"; balance stayed 600.30 | PASS |
| 12 | Extra: search "Doe" (lookup popup logic) | Account 1000 ranked first | Top match account 1000, score 80 (exact last name) | PASS |
| 13 | Extra: search "1001" and "park" | Account 1001 on top | "1001" -> account 1001 (score 100, exact ID); "park" -> account 1001 (score 70, exact first name) | PASS |
| 14 | Extra: search "zzz" and a blank query | Empty result lists, nothing crashes | Both queries returned empty lists | PASS |

### Final data file state after the v1.1 run
```
accounts.txt:
1000,Doe,John,A,600.30
1001,j,park,h,2100.00

transactions.txt:
1000,500.00,Deposit,500.00,2026-09-18 12:52:12     (initial deposit on creation)
1000,0.00,Invalid Transaction,500.00,2026-09-18 12:52:12   (test 2 "abc")
1000,0.00,Invalid Transaction,500.00,2026-09-18 12:52:12   (test 3 -$50)
1000,100.00,Deposit,600.00,2026-09-18 12:52:12     (test 4)
1001,100.00,Deposit,100.00,2026-09-18 12:52:12     (test 6.5 initial deposit)
1001,2000.00,Deposit,2100.00,2026-09-18 12:52:12   (test 7.5)
1000,0.10,Deposit,600.10,2026-09-18 12:52:12       (test 8, Decimal proof)
1000,0.20,Deposit,600.30,2026-09-18 12:52:12       (test 8, Decimal proof)
1000,0.00,Invalid Transaction,600.30,2026-09-18 12:52:12   (test 11 $0)
```

### v1.1 notes
- Old v1.0 test 8 (both amount boxes filled) is retired: the single Amount
  field makes a simultaneous deposit+withdrawal impossible by design, so the
  case was replaced with the Decimal precision proof (new test 8).
- GUI smoke test (inside `nix-shell shell.nix`): main + account creation +
  customer lookup + transaction history windows all constructed, and the
  lookup search ran live against account 1000. Manual clicking/screenshots
  still needed for the CherryTree node.

## v1.0 run 2026-09-18 12:09 (archived, 13/13 passed)

| Test Case | Input | Expected Result | Actual Result | Pass |
|-----------|-------|-----------------|---------------|------|
| 1 | Create account (John, A, Doe, +$500 initial) | Recorded in accounts.txt with ID 1000 | Account 1000 created; record `1000,Doe,John,A,500.00` | PASS |
| 2 | "abc" in deposit field | Error message + transaction blocked | "Please enter numeric values only"; balance stayed 500.00 | PASS |
| 3 | -$50 in withdrawal field | Error message + transaction blocked | "Amount must be greater than zero"; balance stayed 500.00 | PASS |
| 4 | Deposit $100 into account 1000 | Balance reflects +$100 | Balance 600.00 in accounts.txt; log `1000,100.00,Deposit,600.00` | PASS |
| 5 | Withdraw $1000 from account 1000 (balance $600) | Insufficient funds error | "Insufficient funds available"; balance stayed 600.00 | PASS |
| 6 | Clear button with 50 in deposit field | Deposit field cleared | Deposit field blank; other fields kept (Clear is targeted) | PASS |
| 6.5 | Create account (park, h, j, +$100 initial) | Account created, balance 100 | Account 1001 created; record `1001,j,park,h,100.00` | PASS |
| 7 | Reset button with a full form | All fields cleared for new customer | All 8 form fields blank | PASS |
| 7.5 | After reset: deposit $2000 into account 1001 | Transaction processes normally | Balance 2100.00; log `1001,2000.00,Deposit,2100.00` | PASS |
| 8 | Extra: BOTH deposit and withdrawal boxes filled | Blocked, no simultaneous transactions | "Cannot process a deposit and withdrawal at the same time" | PASS |
| 9 | Extra: create account with name "J0hn" | Blocked, letters only in names | "First, Middle, and Last names are required (letters only)"; still only 2 records on file | PASS |
| 10 | Extra: transaction on account 9999 | Account ID not found | "Account ID not found" | PASS |
| 11 | Extra: $0 deposit | Blocked, positive values only | "Amount must be greater than zero" | PASS |

## Notes / Limitations (current)
- v1.4.0: the suite is pytest-based and isolated via `tmp_path`; the old
  "delete the repo's accounts.txt/transactions.txt first" behaviour is gone,
  so a manual run no longer wipes hand-made accounts. Run it with
  `pytest test_bank.py -v` (or `python3 test_bank.py`) inside `nix-shell`,
  which provides pytest and tkinter.
- v1.4.0: the GUI smoke/handler test SKIPs itself when tkinter is missing or
  there is no DISPLAY; on this machine it ran live. Manual clicking with
  screenshots is still the user's visual pass (messageboxes are patched out).
- v1.4.0 input limits: a single amount is capped at $10,000.00
  (`MAX_TRANSACTION_AMOUNT`) and exactly $10,000.00 triggers the CTR note
  (`REPORTING_THRESHOLD`). The two values are intentionally equal; the cap
  is a guard, the threshold is the reporting rule. If the professor wants
  the reporting event to be allowed ABOVE the cap, raise MAX above
  REPORTING_THRESHOLD and re-run tests 19-22.
- v1.4.0: `FORM_FIELD_NAMES` changed meaning. It now lists the six free-text
  boxes Reset blanks; `user_mode` and `transaction_type` reset to their
  defaults (Existing User / Deposit) rather than to a blank string, because
  they are radios with an inherent default.
- The v1.2/v1.3 smoke tests and v1.1-v1.3.1 run tables below are archived.
- Invalid input attempts are logged as `Invalid Transaction` with amount 0.00
  (per PDS section 9 pseudocode). Insufficient-funds errors are shown to the
  user but not logged (matches the PDS pseudocode).
- v1.3.1's two new error messages ("Amount is too large to process",
  "Minimum amount is $0.01") are not yet in PSD section 14's error table -
  add them during the pending PSD update.
- The v1.3.1 radio-startup fix (explicit initial refresh call) is verified
  by code path; a visual/nix-shell smoke pass should confirm the first-paint
  look of the default-selected Deposit toggle.
- Manual flip from New User to Existing with no loaded account blanks the
  balance display (a draft initial deposit is not a real balance); names are
  kept so nothing is re-typed.
- Account editing is deferred (per the student); account type remains
  Checking-only (deferred per the student).
- park.jones.psd.md still describes the v1.0 design; the PDS update is being
  handled by the student.


### Raw pytest -v output

things i didnt think of:
- tmp_path handling
- adding a cap or something similar to the user transactions. might want to
    impliment from the other class where i research for a project before.
- adding a controller for things. I mean i probably should have done this
    but i would've taken me a bit.
- how clean this is(i'll admit, this is pretty kool):
```shell output
    ======================================= test session starts =======================================
    platform linux -- Python 3.13.15, pytest-9.0.3, pluggy-1.6.0 -- /nix/store/xqnbm0vgqcq9b1b54c80qj9s0qhbwa08-python3-3.13.15/bin/python3
    cachedir: .pytest_cache
    rootdir: /home/jar/kilnjar/vaults-jar/school/fall 2026/CIT 244: Python II/wk5
    collected 41 items

    test_bank.py::test_1_create_account_john PASSED                                             [  2%]
    test_bank.py::test_2_nonnumeric_deposit PASSED                                              [  4%]
    test_bank.py::test_3_negative_withdrawal PASSED                                             [  7%]
    test_bank.py::test_4_deposit_100 PASSED                                                     [  9%]
    test_bank.py::test_5_overdraft PASSED                                                       [ 12%]
    test_bank.py::test_6_clear_button PASSED                                                    [ 14%]
    test_bank.py::test_6_5_create_account_park PASSED                                           [ 17%]
    test_bank.py::test_7_reset_button PASSED                                                    [ 19%]
    test_bank.py::test_7_5_deposit_after_reset PASSED                                           [ 21%]
    test_bank.py::test_8_decimal_precision PASSED                                               [ 24%]
    test_bank.py::test_9_invalid_name_on_creation PASSED                                        [ 26%]
    test_bank.py::test_10_unknown_account PASSED                                                [ 29%]
    test_bank.py::test_11_zero_deposit PASSED                                                   [ 31%]
    test_bank.py::test_12_search_by_last_name PASSED                                            [ 34%]
    test_bank.py::test_13_search_by_id_and_first_name PASSED                                    [ 36%]
    test_bank.py::test_14_search_no_match PASSED                                                [ 39%]
    test_bank.py::test_15_user_mode_widget_states PASSED                                        [ 41%]
    test_bank.py::test_16_optional_middle_name PASSED                                           [ 43%]
    test_bank.py::test_17_huge_amount PASSED                                                    [ 46%]
    test_bank.py::test_18_sub_cent_amount PASSED                                                [ 48%]
    test_bank.py::test_19_single_transaction_over_limit PASSED                                  [ 51%]
    test_bank.py::test_20_reporting_threshold_triggers_ctr PASSED                               [ 53%]
    test_bank.py::test_21_initial_deposit_over_limit PASSED                                     [ 56%]
    test_bank.py::test_22_initial_deposit_at_limit_reports PASSED                               [ 58%]
    test_bank.py::test_23_injected_clock_is_used PASSED                                         [ 60%]
    test_bank.py::test_24_whitespace_amount_is_trimmed PASSED                                   [ 63%]
    test_bank.py::test_25_withdraw_exact_balance_allowed PASSED                                 [ 65%]
    test_bank.py::test_26_case_insensitive_search PASSED                                        [ 68%]
    test_bank.py::test_27_controller_update_transaction PASSED                                  [ 70%]
    test_bank.py::test_28_controller_update_error PASSED                                        [ 73%]
    test_bank.py::test_29_controller_create_inline_account PASSED                               [ 75%]
    test_bank.py::test_30_controller_create_inline_account_error PASSED                         [ 78%]
    test_bank.py::test_31_controller_set_user_mode_blanks_draft_balance PASSED                  [ 80%]
    test_bank.py::test_32_controller_set_user_mode_keeps_loaded_balance PASSED                  [ 82%]
    test_bank.py::test_33_controller_clear_and_reset PASSED                                     [ 85%]
    test_bank.py::test_34_controller_load_customer PASSED                                       [ 87%]
    test_bank.py::test_35_format_history_line PASSED                                            [ 90%]
    test_bank.py::test_36_parse_positive_amount_limit PASSED                                    [ 92%]
    test_bank.py::test_37_bank_gui_reexports_helpers PASSED                                     [ 95%]
    test_bank.py::test_38_tests_write_to_tmp_not_repo PASSED                                    [ 97%]
    test_bank.py::test_39_gui_view_constructs PASSED                                            [100%]

    ======================================= 41 passed in 0.08s ========================================

    [nix-shell:~/kilnjar/vaults-jar/school/fall 2026/CIT 244: Python II/wk5]$
```
- Being super specific when auditing is also a thing i noticed that gives benefits,
    i tried it on a specific thing in another codebase and it
    found alot of stuff in my code that i didnt notice.
    It was nice seeing that found.
