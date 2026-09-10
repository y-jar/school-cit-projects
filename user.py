"""Customer class and shared field rules for the bank account register (steps 3 and 4).

The Customer object owns the account data and the transaction math; visLogic
delegates to it and never stores a balance of its own.
"""

NAME_PUNCTUATION_CHARACTERS = "'- "


def name_letters_only(name_text):
    """Return just the letter characters from a name."""
    return "".join(
        character
        for character in name_text
        if character not in NAME_PUNCTUATION_CHARACTERS
    )


def is_valid_name(name_text):
    """A usable name: letters and name punctuation, starting and ending with a letter."""
    if name_text == "":
        return False
    if not name_text[0].isalpha() or not name_text[-1].isalpha():
        return False
    for character_index in range(len(name_text) - 1):
        current_character = name_text[character_index]
        following_character = name_text[character_index + 1]
        if (
            current_character in NAME_PUNCTUATION_CHARACTERS
            and following_character in NAME_PUNCTUATION_CHARACTERS
        ):
            return False
    name_letter_characters = name_letters_only(name_text)
    return name_letter_characters != "" and name_letter_characters.isalpha()


def is_positive_integer(number_text):
    """A usable account number: whole digits greater than zero."""
    number_text = str(number_text)
    return number_text.isdigit() and int(number_text) > 0


def has_money_shape(amount_text):
    """True when the text is digits with at most one dot and two decimals."""
    amount_text = str(amount_text)
    if amount_text.count(".") > 1:
        return False
    whole_digits, dot_found, decimal_digits = amount_text.partition(".")
    if whole_digits != "" and not whole_digits.isdigit():
        return False
    if dot_found and decimal_digits != "" and not decimal_digits.isdigit():
        return False
    if dot_found and len(decimal_digits) > 2:
        return False
    return whole_digits != "" or decimal_digits != ""


def is_positive_amount(amount_text):
    """A usable money value: money-shaped digits and greater than zero."""
    if not has_money_shape(amount_text):
        return False
    return float(amount_text) > 0


class Customer:
    """One bank customer: names, account data, and the running balance.

    Every value is validated on the way in; invalid input raises ValueError
    with a message naming the field. The balance is set once at creation
    and afterwards changes only through deposit() and withdrawal().
    """

    def __init__(
        self,
        firstName,
        middleName,
        lastName,
        accountName,
        accountNumber,
        initialBalance,
    ):
        self.setFirstName(firstName)
        self.setMiddleName(middleName)
        self.setLastName(lastName)
        self.setAccountName(accountName)
        self.setAccountNumber(accountNumber)
        if not is_positive_amount(initialBalance):
            raise ValueError("Initial Balance must be a positive number")
        self.userBalance = float(initialBalance)

    def getFirstName(self):
        return self.firstName

    def getMiddleName(self):
        return self.middleName

    def getLastName(self):
        return self.lastName

    def getAccountName(self):
        return self.accountName

    def getAccountNumber(self):
        return self.accountNumber

    def getUserBalance(self):
        return self.userBalance

    def getFullName(self):
        return f"{self.firstName} {self.middleName} {self.lastName}"

    def setFirstName(self, firstName):
        if not is_valid_name(firstName):
            raise ValueError("First Name is required (letters only)")
        self.firstName = firstName

    def setMiddleName(self, middleName):
        if not is_valid_name(middleName):
            raise ValueError("Middle Name is required (letters only)")
        self.middleName = middleName

    def setLastName(self, lastName):
        if not is_valid_name(lastName):
            raise ValueError("Last Name is required (letters only)")
        self.lastName = lastName

    def setAccountName(self, accountName):
        trimmed_account_name = str(accountName).strip()
        if trimmed_account_name == "":
            raise ValueError("Account Name is required")
        self.accountName = trimmed_account_name

    def setAccountNumber(self, accountNumber):
        accountNumberText = str(accountNumber)
        if not is_positive_integer(accountNumberText):
            raise ValueError("Account Number must be a positive whole number")
        self.accountNumber = int(accountNumberText)

    def deposit(self, depositAmount):
        """Add a positive money amount to the balance, rounded to cents."""
        if not is_positive_amount(depositAmount):
            raise ValueError("Deposit must be a positive number")
        self.userBalance = round(self.userBalance + float(depositAmount), 2)

    def withdrawal(self, withdrawalAmount):
        """Subtract a positive money amount, rounded to cents (may go negative)."""
        if not is_positive_amount(withdrawalAmount):
            raise ValueError("Withdrawal must be a positive number")
        self.userBalance = round(self.userBalance - float(withdrawalAmount), 2)
