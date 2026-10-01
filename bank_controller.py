"""
SimpleBankOrderly - Presentation controller module.
Version: 1.8.0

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

v1.5.0 change (week 6 - MySQL integration): FormState carries an `address`
field. It is a free-text form field (blanked by Reset, filled by lookup, and
forwarded to BankService.create_account), so address collection is testable
headless alongside the names.

v1.6.0 change (week 6 follow-up): `update_account()` intent + the
`update_button_enabled` widget flag. The Update Account button lives beside
Create Account but is enabled only in Existing User mode with a real account
loaded, so the mode rules stay in one pure function and remain headless-tested.

v1.8.0 change (testing audit): the intent methods defensively catch
StorageError from the service and return a `ViewUpdate.error`, so a storage
outage can never raise out of a GUI callback even if a backend slips past the
service's own handling.
"""

__version__ = "1.8.0"

from dataclasses import dataclass, replace
from datetime import datetime

from bank_store import TIMESTAMP_FORMAT
from customer import CTR_NOTE, DEFAULT_ADDRESS, TRANSACTION_TYPES
from storage_errors import StorageError

# ------------------------- User-mode constants -------------------------
EXISTING_USER_MODE = "Existing User"
NEW_USER_MODE = "New User"
USER_MODES = (EXISTING_USER_MODE, NEW_USER_MODE)

# NOTABLE: the free-text fields Reset blanks, in one place. `user_mode` and
# `transaction_type` are deliberately NOT here - they are radios with a
# meaningful default (Existing User / Deposit) rather than a blank state, so
# Reset returns them to those defaults instead. `address` is also NOT here:
# like the radios it has a meaningful default (DEFAULT_ADDRESS /
# "PLEASECHANGEME") that Reset restores instead of blanking. Tests iterate
# this tuple rather than hardcoding field names.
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
    # v1.5.0: address defaults to the placeholder, not blank, so a new account
    # created without a typed address still satisfies the DB's NOT NULL column.
    address: str = DEFAULT_ADDRESS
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


def resolve_widget_states(user_mode, has_loaded_account=False):
    """Pure mapping from the Customer Status radio to widget states.

    New User     -> balance editable, Create button on, Update button off,
                    transactions off
    Existing User -> balance readonly display, Create button off, transactions
                    on, and the Update Account button on ONLY when an account
                    is actually loaded (nothing to update otherwise).
    """
    is_new_user = user_mode == NEW_USER_MODE
    return {
        "balance_editable": is_new_user,
        "create_button_enabled": is_new_user,
        "update_button_enabled": (not is_new_user) and has_loaded_account,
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
        address=customer.address,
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
        """The enabled/editable flags the view should apply right now.

        v1.6.0: passes whether a real account is loaded so the Update Account
        button is live only when there is something to update.
        """
        return resolve_widget_states(
            self.state.user_mode,
            has_loaded_account=self.state.loaded_account_number is not None)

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
        try:
            succeeded, result_message, customer = self.bank_service.process_transaction(
                self.state.account_number, transaction_type, attempted_amount_text)
        except StorageError as storage_error:
            # PDS section 9: the amount is still cleared after the attempt.
            self.state = clear_transaction_fields(self.state)
            return ViewUpdate(error=str(storage_error))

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
        try:
            new_customer, result_message = self.bank_service.create_account(
                self.state.first_name, self.state.middle_name, self.state.last_name,
                self.state.current_balance, address=self.state.address)
        except StorageError as storage_error:
            return ViewUpdate(error=str(storage_error))
        if new_customer is None:
            # stay in New User mode; fields kept so the user can fix them
            return ViewUpdate(error=result_message)
        self.state = load_customer_into_form(self.state, new_customer)
        return ViewUpdate(info=result_message)

    def update_account(self):
        """Update Account button: save the loaded account's names + address.

        v1.6.0: guarded on a loaded account so the button can never edit a
        draft. The service validates exactly like create_account; on success the
        form is re-loaded from the returned Customer (canonical values).
        """
        if self.state.loaded_account_number is None:
            return ViewUpdate(error="Load an account before updating")
        try:
            succeeded, result_message, customer = self.bank_service.update_account(
                self.state.loaded_account_number, self.state.first_name,
                self.state.middle_name, self.state.last_name, self.state.address)
        except StorageError as storage_error:
            return ViewUpdate(error=str(storage_error))
        if not succeeded:
            return ViewUpdate(error=result_message)
        self.state = load_customer_into_form(self.state, customer)
        return ViewUpdate(info=result_message)
