"""Event-handler logic for the bank account register (steps 2 through 4).

Keystroke gates and button behavior live here; the Customer class (user.py)
owns the account data, the validation rules, and the transaction math.
"""

import user

STATUS_ERROR_COLOR = "#ff8a80"
STATUS_SUCCESS_COLOR = "#9be89b"


def letters_only_gate(proposed_text):
    """Keystroke gate for name fields: letters, name punctuation, letter first."""
    if proposed_text == "":
        return True
    if not proposed_text[0].isalpha():
        return False
    proposed_letters = user.name_letters_only(proposed_text)
    return proposed_letters == "" or proposed_letters.isalpha()


def digits_only_gate(proposed_text):
    """Keystroke gate for whole-number fields: digits only."""
    return proposed_text == "" or proposed_text.isdigit()


def positive_amount_gate(proposed_text):
    """Keystroke gate for money fields: money shape or empty while typing."""
    return proposed_text == "" or user.has_money_shape(proposed_text)


def format_as_money(amount):
    """Format a number as dollars via whole cents; negatives show as -$x."""
    cents_amount = round(amount * 100)
    if cents_amount < 0:
        return f"-${abs(cents_amount) / 100:,.2f}"
    return f"${cents_amount / 100:,.2f}"


class RegisterLogic:
    """Button behavior for the register; the Customer object holds the data."""

    NAME_FIELDS = (
        ("First Name", "firstName"),
        ("Middle Name", "middleName"),
        ("Last Name", "lastName"),
    )

    def __init__(
        self, customer_fields, transaction_fields, balance_variable, status_label
    ):
        self.customer_fields = customer_fields
        self.transaction_fields = transaction_fields
        self.balance_variable = balance_variable
        self.status_label = status_label
        self.customer = None

    def on_update_pressed(self):
        """Validate everything, apply one transaction, then clear the amounts."""
        customer_information_error = self.find_customer_information_error()
        if customer_information_error is not None:
            self.report_error(customer_information_error)
            return

        deposit_text = self.transaction_fields["depositAmount"].get().strip()
        withdrawal_text = self.transaction_fields["withdrawalAmount"].get().strip()

        if deposit_text != "" and withdrawal_text != "":
            self.report_error(
                "Choose either a Deposit or a Withdrawal, not both at once"
            )
            return

        if self.customer is None and not self.create_customer():
            return

        if deposit_text != "":
            self.apply_deposit(deposit_text)
        elif withdrawal_text != "":
            self.apply_withdrawal(withdrawal_text)
        else:
            self.save_customer_information()

    def on_reset_pressed(self):
        """Reset button: clear the transaction amounts, same as after a transaction."""
        self.clear_transaction_amounts()
        self.report_success("Deposit and Withdrawal amounts cleared")

    def find_customer_information_error(self):
        """Return an error message for invalid basic info, or None when valid."""
        for field_label, field_key in self.NAME_FIELDS:
            if not user.is_valid_name(self.customer_fields[field_key].get()):
                return f"{field_label} is required (letters only)"
        if self.customer_fields["accountName"].get().strip() == "":
            return "Account Name is required"
        if not user.is_positive_integer(self.customer_fields["accountNumber"].get()):
            return "Account Number must be a positive whole number"
        if not user.is_positive_amount(self.customer_fields["initialBalance"].get()):
            return "Initial Balance must be a positive number"
        return None

    def create_customer(self):
        """Instantiate the Customer from the entered information.

        Returns True when the object was created; False plus a red status
        when the class rejected a value.
        """
        try:
            self.customer = user.Customer(
                self.customer_fields["firstName"].get(),
                self.customer_fields["middleName"].get(),
                self.customer_fields["lastName"].get(),
                self.customer_fields["accountName"].get(),
                self.customer_fields["accountNumber"].get(),
                self.customer_fields["initialBalance"].get(),
            )
        except ValueError as customer_construction_error:
            self.report_error(str(customer_construction_error))
            return False
        self.refresh_balance_display()
        return True

    def save_customer_information(self):
        """Push the current basic info into the Customer through its setters."""
        try:
            self.customer.setFirstName(self.customer_fields["firstName"].get())
            self.customer.setMiddleName(self.customer_fields["middleName"].get())
            self.customer.setLastName(self.customer_fields["lastName"].get())
            self.customer.setAccountName(self.customer_fields["accountName"].get())
            self.customer.setAccountNumber(
                self.customer_fields["accountNumber"].get()
            )
        except ValueError as customer_update_error:
            self.report_error(str(customer_update_error))
            return
        self.report_success(
            f"Account information saved for {self.customer.getFullName()}"
        )

    def apply_deposit(self, deposit_text):
        """Apply a deposit through the Customer, then clear the amounts."""
        try:
            self.customer.deposit(deposit_text)
        except ValueError as deposit_error:
            self.report_error(str(deposit_error))
            return
        self.clear_transaction_amounts()
        self.refresh_balance_display()
        self.report_success(
            f"Deposit of {format_as_money(float(deposit_text))} applied"
            f" - balance {format_as_money(self.customer.getUserBalance())}"
        )

    def apply_withdrawal(self, withdrawal_text):
        """Apply a withdrawal through the Customer, then clear the amounts."""
        try:
            self.customer.withdrawal(withdrawal_text)
        except ValueError as withdrawal_error:
            self.report_error(str(withdrawal_error))
            return
        self.clear_transaction_amounts()
        self.refresh_balance_display()
        self.report_success(
            f"Withdrawal of {format_as_money(float(withdrawal_text))} applied"
            f" - balance {format_as_money(self.customer.getUserBalance())}"
        )

    def clear_transaction_amounts(self):
        """Clear the Deposit and Withdrawal entries for the next transaction."""
        self.transaction_fields["depositAmount"].set("")
        self.transaction_fields["withdrawalAmount"].set("")

    def refresh_balance_display(self):
        """Show the customer's balance, or the not-registered marker."""
        if self.customer is None:
            self.balance_variable.set("not registered")
        else:
            self.balance_variable.set(format_as_money(self.customer.getUserBalance()))

    def report_error(self, message_text):
        """Show an error message in red."""
        self.status_label.config(text=message_text, foreground=STATUS_ERROR_COLOR)

    def report_success(self, message_text):
        """Show a success message in green."""
        self.status_label.config(text=message_text, foreground=STATUS_SUCCESS_COLOR)
