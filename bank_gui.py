"""
SimpleBankOrderly - tkinter GUI module.
Version: 1.6.0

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
    Customer Lookup      - auto-loaded, alphabetically sorted account list
                           with a live Filter box (v1.6.0).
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

v1.5.0 (week 6 - MySQL integration): an Address field was added to the
Customer Information section and the separate Account Creation window, and
the app now builds its default service over build_default_account_store(),
which prefers MySQL and warns-and-falls-back to the file store when the
database is unavailable.

v1.6.0 (week 6 follow-up): an Update Account button sits to the right of the
Create Account button and is enabled only in Existing User mode with a loaded
account, saving edited names + address. The Customer Lookup dialog now
auto-loads every account alphabetically and filters live as the user types.

NOTABLE: tkinter is imported inside a try/except so this module can still be
imported on machines without tkinter (lets the headless test runner reuse the
pure form helpers re-exported below). The GUI itself only starts from main().
"""

__version__ = "1.6.0"

from bank_controller import (EXISTING_USER_MODE, FORM_FIELD_NAMES,
                             NEW_USER_MODE, USER_MODES, BankFormController,
                             clear_transaction_fields, format_history_line,
                             new_blank_form, reset_form_fields,
                             resolve_widget_states)
from bank_store import BankService, filter_accounts
from customer import (ACCOUNT_TYPES, DEFAULT_ACCOUNT_TYPE, DEFAULT_ADDRESS,
                      TRANSACTION_TYPES)
from db_store import build_default_account_store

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
    """Side menu lookup popup: auto-loaded, alphabetically sorted, filterable.

    v1.6.0: on open the dialog loads EVERY account (sorted last, then first,
    then account number) and shows it immediately. Typing in the Filter box
    narrows the list live (account number or name substring), so the user can
    "hone in" without pressing a Search button. Double-click (or Load Account)
    fills the main form.
    """

    def __init__(self, parent_window, bank_service, on_account_selected):
        self.bank_service = bank_service
        self.on_account_selected = on_account_selected

        # NOTABLE: the full alphabetical roster is read ONCE here, so filtering
        # a keystroke is pure in-memory work (no repeated DB/file reads).
        self.all_accounts = self.bank_service.list_accounts_alphabetically()
        self.matching_accounts = list(self.all_accounts)

        self.lookup_window = tk.Toplevel(parent_window)
        self.lookup_window.title("SimpleBankOrderly - Customer Lookup")
        self.lookup_window.configure(bg=THEME["base"])
        self.lookup_window.grab_set()  # modal - main window waits
        self.lookup_window.minsize(width=420, height=400)

        self.filter_var = tk.StringVar()

        search_frame = make_styled_labelframe(self.lookup_window, "Filter")
        search_frame.pack(padx=10, pady=10, fill="x")
        make_styled_label(search_frame, "Hone in on (name or account #):").grid(
            row=0, column=0, sticky="w", pady=2)
        filter_entry = make_styled_entry(search_frame, self.filter_var, width=26)
        filter_entry.grid(row=0, column=1, pady=2, padx=4)
        # NOTABLE: trace fires on every keystroke, so the list filters live.
        self.filter_var.trace_add("write", lambda *_: self._refresh_results())

        button_frame = tk.Frame(self.lookup_window, bg=THEME["base"])
        button_frame.pack(pady=4)
        make_styled_button(button_frame, "Clear Filter", self._on_clear_filter,
                           width=12).pack(side="left", padx=6)
        make_styled_button(button_frame, "Load Account", self._on_load_selected,
                           width=12).pack(side="left", padx=6)
        make_styled_button(button_frame, "Close", self.lookup_window.destroy,
                           width=12).pack(side="left", padx=6)

        results_frame = make_styled_labelframe(self.lookup_window, "Accounts (A-Z)")
        results_frame.pack(padx=10, pady=10, fill="both", expand=True)
        self.results_listbox = tk.Listbox(results_frame, height=10,
                                          bg=THEME["field_bg"], fg=THEME["field_text"],
                                          selectbackground=THEME["accent"],
                                          selectforeground=THEME["text"],
                                          relief="flat", highlightthickness=1,
                                          highlightbackground=THEME["pane"])
        self.results_listbox.pack(fill="both", expand=True)
        self.results_listbox.bind("<Double-1>", lambda mouse_event: self._on_load_selected())
        make_styled_label(results_frame,
                          "Double-click a result to load it into the main form.").pack(anchor="w")
        self._refresh_results()
        filter_entry.focus_set()

    def _refresh_results(self):
        """Re-filter the cached roster and repaint the listbox."""
        self.matching_accounts = filter_accounts(self.all_accounts,
                                                 self.filter_var.get())
        self.results_listbox.delete(0, "end")
        if not self.matching_accounts:
            self.results_listbox.insert("end", "No matching accounts found.")
            return
        for customer in self.matching_accounts:
            result_row = (f"{customer.account_number}  |  {customer.full_name}"
                          f"  |  ${customer.current_balance:.2f}")
            self.results_listbox.insert("end", result_row)

    def _on_clear_filter(self):
        """Clear Filter button: show the whole auto-loaded roster again."""
        self.filter_var.set("")

    def _on_load_selected(self):
        selected_indexes = self.results_listbox.curselection()
        if not selected_indexes or not self.matching_accounts:
            messagebox.showinfo("Customer Lookup",
                                "Select an account to load.",
                                parent=self.lookup_window)
            return
        selected_customer = self.matching_accounts[selected_indexes[0]]
        if self.on_account_selected:
            self.on_account_selected(selected_customer)
        self.lookup_window.destroy()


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
        # v1.5.0: address defaults to the placeholder; blank keeps it.
        self.address_var = tk.StringVar(value=DEFAULT_ADDRESS)
        self.initial_deposit_var = tk.StringVar()
        self.account_type_var = tk.StringVar(value=DEFAULT_ACCOUNT_TYPE)

        info_frame = make_styled_labelframe(self.creation_window, "New Customer Information")
        info_frame.pack(padx=10, pady=10, fill="both", expand=True)

        field_labels = (("First Name:", self.first_name_var),
                        ("Middle Name (optional):", self.middle_name_var),
                        ("Last Name:", self.last_name_var),
                        ("Address:", self.address_var),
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
            self.account_type_var.get(), self.address_var.get())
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
        # v1.5.0: default storage prefers MySQL, falling back to the file store
        # (with a warning) when the database or driver is unavailable.
        self.bank_service = bank_service or BankService(
            account_store=build_default_account_store())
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
        # v1.5.0: address starts at the placeholder (controller.state default).
        self.address_var = tk.StringVar(value=self.controller.state.address)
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

        self._append_history_line(
            "SimpleBankOrderly ready. Customer storage and transactions.txt verified.")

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

        # Rows 1-5: name components (PDS section 3 - names stay split;
        # v1.3: middle is optional, first/last stay required) plus the v1.5.0
        # address (blank keeps the PLEASECHANGEME placeholder).
        info_fields = (("First Name:", self.first_name_var),
                       ("Middle Name (optional):", self.middle_name_var),
                       ("Last Name:", self.last_name_var),
                       ("Account Number:", self.account_number_var),
                       ("Address:", self.address_var))
        for row_index, (label_text, field_var) in enumerate(info_fields, start=1):
            make_styled_label(customer_frame, label_text).grid(row=row_index, column=0,
                                                               sticky="w", pady=2)
            make_styled_entry(customer_frame, field_var, width=22).grid(row=row_index,
                                                                        column=1, pady=2)

        # Row 6: balance - editable Initial Deposit in New User mode, readonly
        # display in Existing User mode (label text follows the mode).
        self.balance_label = make_styled_label(customer_frame, "Current Balance ($):")
        self.balance_label.grid(row=6, column=0, sticky="w", pady=2)
        self.balance_entry = make_styled_entry(customer_frame, self.current_balance_var,
                                               width=22, readonly=True)
        self.balance_entry.grid(row=6, column=1, pady=2)

        # Row 7: the inline account creation button (New User mode only) and,
        # to its right, the Update Account button (Existing User mode only,
        # v1.6.0) that saves edited names + address for the loaded account.
        self.create_account_button = make_styled_button(
            customer_frame, "Create Account", self._on_create_inline_account, width=18)
        self.create_account_button.grid(row=7, column=1, sticky="w", pady=(4, 2))
        self.update_account_button = make_styled_button(
            customer_frame, "Update Account", self._on_update_account, width=18)
        self.update_account_button.grid(row=7, column=2, sticky="w", pady=(4, 2), padx=(6, 0))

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

    def _on_update_account(self):
        """Existing User mode: save the loaded account's edited names + address."""
        self._read_form_into_state()
        update = self.controller.update_account()
        self._write_state_into_form()
        if update.error:
            messagebox.showerror("Account Update Failed", update.error,
                                 parent=self.root_window)
        elif update.info:
            messagebox.showinfo("Account Updated", update.info, parent=self.root_window)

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
        set_button_enabled(self.update_account_button,
                           widget_states["update_button_enabled"])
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
        state.address = self.address_var.get()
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
        self.address_var.set(state.address)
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
