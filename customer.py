"""
SimpleBankOrderly - Customer domain module.
Version: 1.3

Holds the Customer class (the business logic for a single bank account,
per the professor's requirement that business logic live apart from the
GUI) plus the project-wide constants and input validators shared by
every other module.

v1.1 change: all money is decimal.Decimal, never float - balances and
amounts are quantized to MONEY_QUANTUM (two decimal places) so file
records and arithmetic stay exact.

v1.3 change: middle name is optional (deliberate PDS section 8 deviation)
- full_name skips blank parts, and is_valid_optional_name accepts blank OR
alphabetic input.
"""

__version__ = "1.3"

from decimal import Decimal, InvalidOperation

# ------------------------- Project constants (PDS section 7) -------------------------
STARTING_ACCOUNT_NUMBER = 1000        # Account ID issued to the very first account
ACCOUNT_FILE_NAME = "accounts.txt"    # One record per line: number,lastname,firstname,middlename,balance
LOG_FILE_NAME = "transactions.txt"    # Audit entries: number,amount,type,balance,timestamp
DEFAULT_ACCOUNT_TYPE = "Checking"     # Only account type supported right now
ACCOUNT_TYPES = (DEFAULT_ACCOUNT_TYPE,)  # Radio buttons are built from this tuple

# NOTABLE: every money value in the app is a Decimal quantized to this -
# the single source of truth for "two decimal places, always".
MONEY_QUANTUM = Decimal("0.01")


def as_money(value):
    """Coerce str/int/Decimal into a 2-place Decimal (never float math)."""
    return Decimal(str(value)).quantize(MONEY_QUANTUM)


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
        self.current_balance = (self.current_balance + as_money(amount)).quantize(MONEY_QUANTUM)
        return True, f"Deposit of ${amount:.2f} completed"

    def withdraw(self, amount):
        """Subtract a strictly positive amount when funds allow.
        Returns (success: bool, message: str) so callers can report results."""
        if amount <= 0:
            return False, "Amount must be greater than zero"
        if amount > self.current_balance:
            return False, "Insufficient funds available"
        self.current_balance = (self.current_balance - as_money(amount)).quantize(MONEY_QUANTUM)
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


def parse_positive_amount(amount_text):
    """Convert text into a positive Decimal money value.

    NOTABLE: single validator reused by initial deposits, deposits, and
    withdrawals so every numeric field obeys the same rules. Decimal
    parsing also rejects NaN/Infinity strings that float() would accept.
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
    return amount_value.quantize(MONEY_QUANTUM), None
