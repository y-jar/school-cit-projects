"""
SimpleBankOrderly - tkinter GUI module.
Version: 1.0

Two windows (professor's design):
    Main window          - customer info fields, deposit/withdrawal boxes,
                           Deposit/Withdrawal radio buttons, and the
                           Update / Clear / Reset / Exit buttons, plus a
                           side menu (Create Account, Customer Lookup,
                           Transaction History) on the left (PDS section 11).
    Account Creation     - separate Toplevel window with the name fields,
                           initial deposit, and account type radio; routine
                           transactions stay on the main window.

NOTABLE: tkinter is imported inside a try/except so this module can still be
imported on machines without tkinter (lets the headless test runner reuse the
pure form helpers below). The GUI itself only starts from main().
"""

__version__ = "1.0"

from datetime import datetime

from bank_store import BankService
from customer import ACCOUNT_TYPES, DEFAULT_ACCOUNT_TYPE

try:
    import tkinter as tk
    from tkinter import messagebox, scrolledtext
    TKINTER_AVAILABLE = True
except ImportError:  # headless machine: helpers below still work
    TKINTER_AVAILABLE = False

# ------------------------- Pure form helpers (headless-testable) -------------------------
# NOTABLE: Clear and Reset are pure functions over a plain dict so the PDS
# section 15 button tests can run without a display.

FORM_FIELD_NAMES = ("first_name", "middle_name", "last_name", "account_number",
                    "current_balance", "transaction_type",
                    "deposit_amount", "withdrawal_amount")


def new_blank_form():
    """Blank form template used by the Reset button."""
    return {field_name: "" for field_name in FORM_FIELD_NAMES}


def clear_transaction_fields(form):
    """Clear button: blank only the Deposit/Withdrawal amount fields."""
    updated_form = dict(form)
    updated_form["deposit_amount"] = ""
    updated_form["withdrawal_amount"] = ""
    return updated_form


def reset_form_fields(form):
    """Reset button: blank every field, ready for a new customer."""
    return new_blank_form()


def format_history_line(timestamp_text, transaction_type, amount_text, succeeded, message):
    """PDS section 4 output row: (DATE)-TRANSACTIONTYPE-AMOUNT-COMPLETED||FAILED."""
    status_text = "COMPLETED" if succeeded else "FAILED"
    displayed_amount = amount_text.strip() if amount_text.strip() else "0.00"
    return f"{timestamp_text}-{transaction_type}-{displayed_amount}-{status_text} | {message}"


class AccountCreationWindow:
    """The separate account creation window (used less often than transactions)."""

    def __init__(self, parent_window, bank_service, on_account_created):
        self.bank_service = bank_service
        self.on_account_created = on_account_created

        self.creation_window = tk.Toplevel(parent_window)
        self.creation_window.title("SimpleBankOrderly - Account Creation")
        self.creation_window.grab_set()  # NOTABLE: modal - main window waits

        self.first_name_var = tk.StringVar()
        self.middle_name_var = tk.StringVar()
        self.last_name_var = tk.StringVar()
        self.initial_deposit_var = tk.StringVar()
        self.account_type_var = tk.StringVar(value=DEFAULT_ACCOUNT_TYPE)

        info_frame = tk.LabelFrame(self.creation_window, text="New Customer Information", padx=10, pady=10)
        info_frame.pack(padx=10, pady=10, fill="both", expand=True)

        field_labels = (("First Name:", self.first_name_var),
                        ("Middle Name:", self.middle_name_var),
                        ("Last Name:", self.last_name_var),
                        ("Initial Deposit ($):", self.initial_deposit_var))
        for row_index, (label_text, field_var) in enumerate(field_labels):
            tk.Label(info_frame, text=label_text).grid(row=row_index, column=0, sticky="w", pady=3)
            tk.Entry(info_frame, textvariable=field_var, width=24).grid(row=row_index, column=1, pady=3)

        # Account type radios are built from ACCOUNT_TYPES (only Checking for now)
        type_row_index = len(field_labels)
        tk.Label(info_frame, text="Account Type:").grid(row=type_row_index, column=0, sticky="w", pady=3)
        for type_index, account_type in enumerate(ACCOUNT_TYPES):
            tk.Radiobutton(info_frame, text=account_type, variable=self.account_type_var,
                           value=account_type).grid(row=type_row_index, column=1,
                                                    sticky="w", padx=type_index * 10)

        button_frame = tk.Frame(self.creation_window)
        button_frame.pack(pady=8)
        tk.Button(button_frame, text="Create Account", width=14,
                  command=self._on_create).pack(side="left", padx=6)
        tk.Button(button_frame, text="Close Window", width=14,
                  command=self.creation_window.destroy).pack(side="left", padx=6)

    def _on_create(self):
        new_customer, result_message = self.bank_service.create_account(
            self.first_name_var.get(), self.middle_name_var.get(),
            self.last_name_var.get(), self.initial_deposit_var.get(),
            self.account_type_var.get())
        if new_customer is None:
            messagebox.showerror("Account Creation Failed", result_message, parent=self.creation_window)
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
        self.root_window.minsize(width=560, height=520)

        self.first_name_var = tk.StringVar()
        self.middle_name_var = tk.StringVar()
        self.last_name_var = tk.StringVar()
        self.account_number_var = tk.StringVar()
        self.current_balance_var = tk.StringVar()
        self.transaction_type_var = tk.StringVar(value="Deposit")  # radio default
        self.deposit_amount_var = tk.StringVar()
        self.withdrawal_amount_var = tk.StringVar()

        self._build_side_menu()
        self._build_main_area()
        self._append_history_line("SimpleBankOrderly ready. accounts.txt and transactions.txt verified.")

    # ------------------------- Window construction -------------------------
    def _build_side_menu(self):
        """Left-side navigation (PDS section 11): create, lookup, history."""
        side_menu_frame = tk.LabelFrame(self.root_window, text="Menu", padx=8, pady=8)
        side_menu_frame.pack(side="left", fill="y", padx=(8, 4), pady=8)

        tk.Button(side_menu_frame, text="Create Account", width=18,
                  command=self._on_open_creation_window).pack(pady=4)
        tk.Button(side_menu_frame, text="Customer Lookup", width=18,
                  command=self._on_lookup).pack(pady=4)
        tk.Button(side_menu_frame, text="Transaction History", width=18,
                  command=self._on_show_history).pack(pady=4)

    def _build_main_area(self):
        main_frame = tk.Frame(self.root_window)
        main_frame.pack(side="left", fill="both", expand=True, padx=(4, 8), pady=8)

        customer_frame = tk.LabelFrame(main_frame, text="Customer Information", padx=10, pady=8)
        customer_frame.pack(fill="x")
        info_fields = (("First Name:", self.first_name_var, "normal"),
                       ("Middle Name:", self.middle_name_var, "normal"),
                       ("Last Name:", self.last_name_var, "normal"),
                       ("Account Number:", self.account_number_var, "normal"),
                       ("Current Balance ($):", self.current_balance_var, "readonly"))
        for row_index, (label_text, field_var, entry_state) in enumerate(info_fields):
            tk.Label(customer_frame, text=label_text).grid(row=row_index, column=0, sticky="w", pady=2)
            balance_entry = tk.Entry(customer_frame, textvariable=field_var, width=22, state=entry_state)
            balance_entry.grid(row=row_index, column=1, pady=2)
        # NOTABLE: the balance box is readonly - it is a display fed by the
        # account file, never typed by hand.

        transaction_frame = tk.LabelFrame(main_frame, text="Transaction", padx=10, pady=8)
        transaction_frame.pack(fill="x", pady=8)
        tk.Label(transaction_frame, text="Type:").grid(row=0, column=0, sticky="w")
        tk.Radiobutton(transaction_frame, text="Deposit", variable=self.transaction_type_var,
                       value="Deposit").grid(row=0, column=1, sticky="w")
        tk.Radiobutton(transaction_frame, text="Withdrawal", variable=self.transaction_type_var,
                       value="Withdrawal").grid(row=0, column=2, sticky="w")
        tk.Label(transaction_frame, text="Deposit Amount ($):").grid(row=1, column=0, sticky="w", pady=2)
        tk.Entry(transaction_frame, textvariable=self.deposit_amount_var, width=16).grid(row=1, column=1, pady=2)
        tk.Label(transaction_frame, text="Withdrawal Amount ($):").grid(row=2, column=0, sticky="w", pady=2)
        tk.Entry(transaction_frame, textvariable=self.withdrawal_amount_var, width=16).grid(row=2, column=1, pady=2)

        button_frame = tk.Frame(main_frame)
        button_frame.pack(fill="x", pady=4)
        main_buttons = (("Update", self._on_update), ("Clear", self._on_clear),
                        ("Reset", self._on_reset), ("Exit", self._on_exit))
        for button_text, button_command in main_buttons:
            tk.Button(button_frame, text=button_text, width=10,
                      command=button_command).pack(side="left", padx=6)

        history_frame = tk.LabelFrame(main_frame, text="History", padx=6, pady=6)
        history_frame.pack(fill="both", expand=True, pady=(8, 0))
        self.history_text = scrolledtext.ScrolledText(history_frame, height=10,
                                                      width=60, state="disabled")
        self.history_text.pack(fill="both", expand=True)

    # ------------------------- Button handlers -------------------------
    def _on_open_creation_window(self):
        AccountCreationWindow(self.root_window, self.bank_service,
                              on_account_created=self._load_customer)

    def _on_lookup(self):
        """Side menu lookup: fill the form from the account file."""
        customer = self.bank_service.lookup_account(self.account_number_var.get())
        if customer is None:
            messagebox.showerror("Lookup Failed", "Account ID not found", parent=self.root_window)
            return
        self._load_customer(customer)

    def _on_update(self):
        """Update button: one deposit OR one withdrawal, then auto-clear amounts."""
        succeeded, result_message, customer = self.bank_service.process_transaction(
            self.account_number_var.get(), self.transaction_type_var.get(),
            self.deposit_amount_var.get(), self.withdrawal_amount_var.get())
        attempted_amount_text = self.deposit_amount_var.get() or self.withdrawal_amount_var.get()
        timestamp_text = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._append_history_line(format_history_line(
            timestamp_text, self.transaction_type_var.get(), attempted_amount_text,
            succeeded, result_message))
        if succeeded:
            self.current_balance_var.set(f"{customer.current_balance:.2f}")
        else:
            messagebox.showerror("Transaction Failed", result_message, parent=self.root_window)
        # PDS section 9: amounts are cleared after every transaction attempt
        self._clear_transaction_inputs()

    def _on_clear(self):
        """Clear button: deposit/withdrawal boxes only."""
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
        """Side menu history: log entries for the entered account number."""
        customer = self.bank_service.lookup_account(self.account_number_var.get())
        if customer is None:
            messagebox.showerror("History Unavailable", "Account ID not found", parent=self.root_window)
            return
        self._append_history_line(f"--- Transaction history for account {customer.account_number} ---")
        for log_entry in self.bank_service.get_history(customer.account_number):
            self._append_history_line(log_entry)

    def _on_exit(self):
        self.root_window.destroy()  # every change is already saved to file

    # ------------------------- Internal helpers -------------------------
    def _clear_transaction_inputs(self):
        self.deposit_amount_var.set("")
        self.withdrawal_amount_var.set("")

    def _load_customer(self, customer):
        """Fill the form after a lookup or a fresh account creation."""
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
                         "Install a Tk-enabled Python (e.g. python3 -full) to run the GUI.")
    root_window = tk.Tk()
    SimpleBankApp(root_window)
    root_window.mainloop()


if __name__ == "__main__":
    main()
