"""
SimpleBankOrderly - Customer domain module.
Version: 1.8.0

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

v1.5.0 changes (week 6 - MySQL integration):
    - the Customer now carries an `address` field (the professor's week 6
      requirement). Blank/omitted addresses fall back to DEFAULT_ADDRESS
      ("PLEASECHANGEME") so the database's NOT NULL address column is always
      satisfied while a real address has not been entered yet.

v1.8.0 change (testing audit): MAX_NAME_LENGTH (64) + is_valid_name_length()
    - the name fields now respect the same width as the customer DB columns, so
      an over-length name is a clean validation error instead of a MySQL
      "Data too long" crash under strict mode.
"""

__version__ = "1.8.0"

from decimal import Decimal, InvalidOperation

# ------------------------- Project constants (PDS section 7) -------------------------
STARTING_ACCOUNT_NUMBER = 1000        # Account ID issued to the very first account
ACCOUNT_FILE_NAME = "accounts.txt"    # One record per line: number,lastname,firstname,middlename,balance
LOG_FILE_NAME = "transactions.txt"    # Audit entries: number,amount,type,balance,timestamp
BALANCE_SNAPSHOT_FILE_NAME = "balances.txt"  # Recovery snapshot: number,first,last,balance,timestamp
DEFAULT_ACCOUNT_TYPE = "Checking"     # Only account type supported right now
ACCOUNT_TYPES = (DEFAULT_ACCOUNT_TYPE,)  # Radio buttons are built from this tuple

# NOTABLE: the single timestamp format for every on-disk audit line (the
# transaction log, the balance snapshot) and the GUI history row. Lives in this
# shared base module so bank_store.py and balance_snapshot.py can never drift.
TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"

# NOTABLE (v1.5.0): the placeholder stored in the database's NOT NULL address
# column until a real address is entered. One constant so the domain default,
# the GUI field, and the legacy-file migration all agree on the same string.
DEFAULT_ADDRESS = "PLEASECHANGEME"
MAX_ADDRESS_LENGTH = 255               # Matches the customer.address column width (setup note section 4)
MAX_NAME_LENGTH = 64                   # Matches the last/first/middle VARCHAR(64) columns (v1.8.0)

# NOTABLE (v1.3.1): the only transaction directions the app accepts - the
# service layer's type check and the GUI's Deposit/Withdrawal radios are
# both built from this tuple so the two can never drift apart.
TRANSACTION_TYPES = ("Deposit", "Withdrawal")

# NOTABLE (v1.9.0): audit type for a deletion. Deliberately NOT in
# TRANSACTION_TYPES - that tuple builds the GUI's Deposit/Withdrawal radio row
# and gates process_transaction(), so "DELETE" there would add a bogus radio
# and let a transaction call masquerade as a deletion.
DELETE_TRANSACTION_TYPE = "DELETE"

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
                 current_balance, account_type=DEFAULT_ACCOUNT_TYPE,
                 address=DEFAULT_ADDRESS):
        self.first_name = first_name
        self.middle_name = middle_name
        self.last_name = last_name
        self.account_number = account_number
        self.account_type = account_type
        self.current_balance = as_money(current_balance)
        # NOTABLE (v1.5.0): a blank/omitted address resolves to the placeholder
        # so the future database column (NOT NULL) is always satisfiable.
        self.address = (address or DEFAULT_ADDRESS).strip() or DEFAULT_ADDRESS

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


def is_valid_name_length(name_text):
    """True when a name field fits the database VARCHAR(64) column (v1.8.0).

    NOTABLE: names are already letters-only; this only guards the width so an
    over-long name is rejected by the app rather than raising a MySQL
    "Data too long" error under STRICT_TRANS_TABLES.
    """
    return len((name_text or "").strip()) <= MAX_NAME_LENGTH


def is_valid_optional_address(address_text):
    """True when an address is blank OR fits the database column width.

    NOTABLE (v1.5.0): the address is OPTIONAL (a blank keeps the placeholder
    default), but anything provided must fit the customer.address column so
    the value can never be truncated silently by MySQL. Unlike names, an
    address legitimately contains digits, spaces, and punctuation.
    """
    cleaned_address = (address_text or "").strip()
    return len(cleaned_address) <= MAX_ADDRESS_LENGTH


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
