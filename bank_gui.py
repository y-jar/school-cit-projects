"""
SimpleBankOrderly - tkinter GUI module.
Version: 1.1

Windows:
    Main window          - customer info fields, ONE Amount field with the
                           Deposit/Withdrawal radio choosing direction, and
                           the Update / Clear / Reset buttons. Side menu on
                           the left (PDS section 11): Create Account,
                           Customer Lookup, Transaction History, and Exit
                           (v1.1: Exit lives in the menu now).
    Account Creation     - separate Toplevel window with the name fields,
                           initial deposit, and account type radio.
    Customer Lookup      - v1.1 popup: search by Account ID OR Name, ranked
                           results best-match-first, double-click to load.
    Transaction History  - v1.1 popup: prompt for Account ID, show that
                           account's log entries inside the popup.

Theme: dark cloud blue (#4F587E) with lighter accent widgets - every
window reads from the THEME dict so all four stay cohesive.

NOTABLE: tkinter is imported inside a try/except so this module can still be
imported on machines without tkinter (lets the headless test runner reuse the
pure form helpers below). The GUI itself only starts from main().
"""

__version__ = "1.1"

from datetime import datetime

from bank_store import BankService
from customer import ACCOUNT_TYPES, DEFAULT_ACCOUNT_TYPE

try:
    import tkinter as tk
    from tkinter import messagebox, scrolledtext
    TKINTER_AVAILABLE = True
except ImportError:  # headless machine: helpers below still work
    TKINTER_AVAILABLE = False

# ------------------------- Theme: dark cloud blue -------------------------
# NOTABLE: THEME is the single source of color truth for all four windows.
THEME = {
    "base": "#4F587E",           # dark cloud blue - window/frame background
    "accent": "#7B87AE",         # lighter accent - buttons
    "accent_active": "#8D99C4",  # button hover/pressed shade
    "field_bg": "#E9EBF5",       # light entry/listbox background
    "field_text": "#23283B",     # dark text inside entries
    "text": "#E7EAF4",           # light label text on the dark background
    "pane": "#3A4262",           # darker results/history pane background
}

# ------------------------- Pure form helpers (headless-testable) -------------------------
# NOTABLE: Clear and Reset are pure functions over a plain dict so the PDS
# section 15 button tests can run without a display. v1.1: one amount field
# (transaction_amount) replaces the old deposit/withdrawal pair.

FORM_FIELD_NAMES = ("first_name", "middle_name", "last_name", "account_number",
                    "current_balance", "transaction_type", "transaction_amount")


def new_blank_form():
    """Blank form template used by the Reset button."""
    return {field_name: "" for field_name in FORM_FIELD_NAMES}


def clear_transaction_fields(form):
    """Clear button: blank only the transaction amount field."""
    updated_form = dict(form)
    updated_form["transaction_amount"] = ""
    return updated_form


def reset_form_fields(form):
    """Reset button: blank every field, ready for a new customer."""
    return new_blank_form()


def format_history_line(timestamp_text, transaction_type, amount_text, succeeded, message):
    """PDS section 4 output row: (DATE)-TRANSACTIONTYPE-AMOUNT-COMPLETED||FAILED."""
    status_text = "COMPLETED" if succeeded else "FAILED"
    displayed_amount = amount_text.strip() if amount_text.strip() else "0.00"
    return f"{timestamp_text}-{transaction_type}-{displayed_amount}-{status_text} | {message}"


# ------------------------- Themed widget factories (reusable across windows) -------------------------
def make_styled_label(parent_window, label_text):
    """Light text label for the dark cloud blue background."""
    return tk.Label(parent_window, text=label_text,
                    bg=THEME["base"], fg=THEME["text"])


def make_styled_entry(parent_window, textvariable=None, width=22, readonly=False):
    """Light entry field with dark text; readonly keeps the light look."""
    return tk.Entry(parent_window, textvariable=textvariable, width=width,
                    bg=THEME["field_bg"], fg=THEME["field_text"],
                    readonlybackground=THEME["field_bg"],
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
                     relief="flat", bd=2, padx=10, pady=3, cursor="hand2")


def make_styled_labelframe(parent_window, frame_text):
    """Dark labelframe with light caption text."""
    return tk.LabelFrame(parent_window, text=frame_text, padx=10, pady=8,
                         bg=THEME["base"], fg=THEME["text"], bd=2)


def make_styled_radiobutton(parent_window, radio_text, textvariable, radio_value):
    """Dark radio whose indicator lights up in the field color."""
    return tk.Radiobutton(parent_window, text=radio_text, variable=textvariable,
                          value=radio_value, bg=THEME["base"], fg=THEME["text"],
                          selectcolor=THEME["field_bg"],
                          activebackground=THEME["base"], activeforeground=THEME["text"])


class CustomerLookupDialog:
    """Side menu lookup popup (v1.1): search by Account ID OR Name.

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
    """Side menu history popup (v1.1): prompt for Account ID, then show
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
                        ("Middle Name:", self.middle_name_var),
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
        for type_index, account_type in enumerate(ACCOUNT_TYPES):
            make_styled_radiobutton(info_frame, account_type, self.account_type_var,
                                    account_type).grid(row=type_row_index, column=1,
                                                       sticky="w", padx=type_index * 10)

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
    """Main window: everything except account creation lives here."""

    def __init__(self, root_window, bank_service=None):
        self.bank_service = bank_service or BankService()
        self.root_window = root_window
        self.root_window.title("SimpleBankOrderly - Main Window")
        self.root_window.configure(bg=THEME["base"])
        self.root_window.minsize(width=560, height=520)

        self.first_name_var = tk.StringVar()
        self.middle_name_var = tk.StringVar()
        self.last_name_var = tk.StringVar()
        self.account_number_var = tk.StringVar()
        self.current_balance_var = tk.StringVar()
        self.transaction_type_var = tk.StringVar(value="Deposit")  # radio default
        self.transaction_amount_var = tk.StringVar()  # v1.1: the ONE amount field

        self._build_side_menu()
        self._build_main_area()
        self._append_history_line("SimpleBankOrderly ready. accounts.txt and transactions.txt verified.")

    # ------------------------- Window construction -------------------------
    def _build_side_menu(self):
        """Left-side navigation (PDS section 11) plus Exit (v1.1 move)."""
        side_menu_frame = make_styled_labelframe(self.root_window, "Menu")
        side_menu_frame.pack(side="left", fill="y", padx=(8, 4), pady=8)

        menu_buttons = (("Create Account", self._on_open_creation_window),
                        ("Customer Lookup", self._on_lookup),
                        ("Transaction History", self._on_show_history))
        for button_text, button_command in menu_buttons:
            make_styled_button(side_menu_frame, button_text, button_command,
                               width=18).pack(pady=4)
        # NOTABLE: Exit moved here in v1.1 - it quits the app, so it belongs
        # with navigation, not beside the per-transaction function buttons.
        make_styled_button(side_menu_frame, "Exit", self._on_exit,
                           width=18).pack(side="bottom", pady=4)

    def _build_main_area(self):
        main_frame = tk.Frame(self.root_window, bg=THEME["base"])
        main_frame.pack(side="left", fill="both", expand=True, padx=(4, 8), pady=8)

        customer_frame = make_styled_labelframe(main_frame, "Customer Information")
        customer_frame.pack(fill="x")
        info_fields = (("First Name:", self.first_name_var, False),
                       ("Middle Name:", self.middle_name_var, False),
                       ("Last Name:", self.last_name_var, False),
                       ("Account Number:", self.account_number_var, False),
                       ("Current Balance ($):", self.current_balance_var, True))
        for row_index, (label_text, field_var, is_readonly) in enumerate(info_fields):
            make_styled_label(customer_frame, label_text).grid(row=row_index, column=0,
                                                               sticky="w", pady=2)
            make_styled_entry(customer_frame, field_var, width=22,
                              readonly=is_readonly).grid(row=row_index, column=1, pady=2)
        # NOTABLE: the balance box is readonly - it is a display fed by the
        # account file, never typed by hand.

        transaction_frame = make_styled_labelframe(main_frame, "Transaction")
        transaction_frame.pack(fill="x", pady=8)
        make_styled_label(transaction_frame, "Type:").grid(row=0, column=0, sticky="w")
        make_styled_radiobutton(transaction_frame, "Deposit", self.transaction_type_var,
                                "Deposit").grid(row=0, column=1, sticky="w")
        make_styled_radiobutton(transaction_frame, "Withdrawal", self.transaction_type_var,
                                "Withdrawal").grid(row=0, column=2, sticky="w")
        # v1.1: ONE amount field - the radio picks the direction, so a
        # simultaneous deposit+withdrawal is impossible by design.
        make_styled_label(transaction_frame, "Amount ($):").grid(row=1, column=0,
                                                                 sticky="w", pady=4)
        make_styled_entry(transaction_frame, self.transaction_amount_var,
                          width=16).grid(row=1, column=1, pady=4)

        button_frame = tk.Frame(main_frame, bg=THEME["base"])
        button_frame.pack(fill="x", pady=4)
        main_buttons = (("Update", self._on_update), ("Clear", self._on_clear),
                        ("Reset", self._on_reset))
        for button_text, button_command in main_buttons:
            make_styled_button(button_frame, button_text, button_command,
                               width=10).pack(side="left", padx=6)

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
        """Side menu lookup: opens the ranked search popup (v1.1)."""
        CustomerLookupDialog(self.root_window, self.bank_service,
                             on_account_selected=self._load_customer)

    def _on_update(self):
        """Update button: one deposit OR one withdrawal, then auto-clear the amount."""
        succeeded, result_message, customer = self.bank_service.process_transaction(
            self.account_number_var.get(), self.transaction_type_var.get(),
            self.transaction_amount_var.get())
        attempted_amount_text = self.transaction_amount_var.get()
        timestamp_text = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._append_history_line(format_history_line(
            timestamp_text, self.transaction_type_var.get(), attempted_amount_text,
            succeeded, result_message))
        if succeeded:
            self.current_balance_var.set(f"{customer.current_balance:.2f}")
        else:
            messagebox.showerror("Transaction Failed", result_message, parent=self.root_window)
        # PDS section 9: the amount is cleared after every transaction attempt
        self._clear_transaction_inputs()

    def _on_clear(self):
        """Clear button: the amount field only."""
        self._clear_transaction_inputs()

    def _on_reset(self):
        """Reset button: every box cleared for the next customer."""
        self.first_name_var.set("")
        self.middle_name_var.set("")
        self.last_name_var.set("")
        self.account_number_var.set("")
        self.current_balance_var.set("")
        self.transaction_type_var.set("Deposit")
        self._clear_transaction_inputs()

    def _on_show_history(self):
        """Side menu history: opens the Account ID prompt popup (v1.1)."""
        TransactionHistoryDialog(self.root_window, self.bank_service)

    def _on_exit(self):
        self.root_window.destroy()  # every change is already saved to file

    # ------------------------- Internal helpers -------------------------
    def _clear_transaction_inputs(self):
        self.transaction_amount_var.set("")

    def _load_customer(self, customer):
        """Fill the form after a lookup search or a fresh account creation."""
        self.first_name_var.set(customer.first_name)
        self.middle_name_var.set(customer.middle_name)
        self.last_name_var.set(customer.last_name)
        self.account_number_var.set(str(customer.account_number))
        self.current_balance_var.set(f"{customer.current_balance:.2f}")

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
