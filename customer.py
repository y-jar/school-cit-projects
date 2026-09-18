"""
SimpleBankOrderly - Customer domain module.
Version: 1.0

Holds the Customer class (the business logic for a single bank account,
per the professor's requirement that business logic live apart from the
GUI) plus the project-wide constants and input validators shared by
every other module.
"""

__version__ = "1.0"

# ------------------------- Project constants (PDS section 7) -------------------------
STARTING_ACCOUNT_NUMBER = 1000        # Account ID issued to the very first account
ACCOUNT_FILE_NAME = "accounts.txt"    # One record per line: number,lastname,firstname,middlename,balance
LOG_FILE_NAME = "transactions.txt"    # Audit entries: number,amount,type,balance,timestamp
DEFAULT_ACCOUNT_TYPE = "Checking"     # Only account type supported right now
ACCOUNT_TYPES = (DEFAULT_ACCOUNT_TYPE,)  # Radio buttons are built from this tuple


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
        # round() on every write keeps float drift out of the record files
        self.current_balance = round(float(current_balance), 2)

    # NOTABLE: full_name is a computed property, never stored - the PDS keeps
    # names split into components so files stay searchable field-by-field.
    @property
    def full_name(self):
        return f"{self.first_name} {self.middle_name} {self.last_name}"

    def deposit(self, amount):
        """Add a strictly positive amount to the balance.
        Returns (success: bool, message: str) so callers can report results."""
        if amount <= 0:
            return False, "Amount must be greater than zero"
        self.current_balance = round(self.current_balance + amount, 2)
        return True, f"Deposit of ${amount:.2f} completed"

    def withdraw(self, amount):
        """Subtract a strictly positive amount when funds allow.
        Returns (success: bool, message: str) so callers can report results."""
        if amount <= 0:
            return False, "Amount must be greater than zero"
        if amount > self.current_balance:
            return False, "Insufficient funds available"
        self.current_balance = round(self.current_balance - amount, 2)
        return True, f"Withdrawal of ${amount:.2f} completed"


def is_valid_name(name_text):
    """True when a name field is non-blank and alphabetic only (PDS section 8)."""
    cleaned_name = (name_text or "").strip()
    return bool(cleaned_name) and cleaned_name.isalpha()


def parse_positive_amount(amount_text):
    """Convert text into a positive, 2-decimal money value.

    NOTABLE: single validator reused by initial deposits, deposits, and
    withdrawals so every numeric field obeys the same rules.
    Returns (value, None) on success or (None, error_message) on failure.
    """
    try:
        amount_value = float(str(amount_text).strip())
    except ValueError:
        return None, "Please enter numeric values only"
    if amount_value <= 0:
        return None, "Amount must be greater than zero"
    return round(amount_value, 2), None
