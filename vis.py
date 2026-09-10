"""GUI layer for the bank account register prototype (step 1).

All tkinter widget building lives here. Event-handler logic is added in
step 2 inside visLogic.py.
"""

import tkinter as tk

ENTRY_WIDTH = 25


def run():
    """Open the register window and hand control to tkinter's main loop."""
    root_window = tk.Tk()
    root_window.title("Bank Account Register")
    root_window.resizable(width=False, height=False)

    build_customer_frame(root_window)
    build_transaction_frame(root_window)

    root_window.mainloop()


def build_customer_frame(parent_window):
    """Build the Customer Information section and return its field variables."""
    customer_frame = tk.LabelFrame(
        parent_window, text="Customer Information", padx=10, pady=10
    )
    customer_frame.pack(fill="both", expand=True, padx=10, pady=(10, 5))
    customer_frame.columnconfigure(1, weight=1)

    firstName = tk.StringVar()
    middleName = tk.StringVar()
    lastName = tk.StringVar()
    accountName = tk.StringVar()
    accountNumber = tk.StringVar()
    initialBalance = tk.StringVar()

    information_fields = [
        ("First Name", firstName),
        ("Middle Name", middleName),
        ("Last Name", lastName),
        ("Account Name", accountName),
        ("Account Number", accountNumber),
        ("Initial Balance", initialBalance),
    ]

    for row_index, (field_label, field_variable) in enumerate(information_fields):
        add_input_field(customer_frame, field_label, field_variable, row_index)

    return {
        "firstName": firstName,
        "middleName": middleName,
        "lastName": lastName,
        "accountName": accountName,
        "accountNumber": accountNumber,
        "initialBalance": initialBalance,
    }


def build_transaction_frame(parent_window):
    """Build the separated Transactions island and return its field variables."""
    transaction_frame = tk.LabelFrame(
        parent_window, text="Transactions", padx=10, pady=10
    )
    transaction_frame.pack(fill="both", expand=True, padx=10, pady=(5, 10))
    transaction_frame.columnconfigure(1, weight=1)

    depositAmount = tk.StringVar()
    withdrawalAmount = tk.StringVar()

    add_input_field(transaction_frame, "Deposit", depositAmount, row_index=0)
    add_input_field(transaction_frame, "Withdrawal", withdrawalAmount, row_index=1)

    update_button = tk.Button(
        transaction_frame, text="Update", width=10, command=on_update_pressed
    )
    update_button.grid(row=2, column=0, sticky="e", padx=(0, 10), pady=(10, 0))

    reset_button = tk.Button(
        transaction_frame, text="Reset", width=10, command=on_reset_pressed
    )
    reset_button.grid(row=2, column=1, sticky="w", pady=(10, 0))

    return {
        "depositAmount": depositAmount,
        "withdrawalAmount": withdrawalAmount,
    }


def add_input_field(parent_frame, label_text, field_variable, row_index):
    """Add one label + entry row to a form section."""
    field_label = tk.Label(parent_frame, text=label_text)
    field_label.grid(row=row_index, column=0, sticky="e", padx=(0, 10), pady=2)

    field_entry = tk.Entry(
        parent_frame, textvariable=field_variable, width=ENTRY_WIDTH
    )
    field_entry.grid(row=row_index, column=1, sticky="ew", pady=2)


def on_update_pressed():
    """Placeholder: real Update behavior arrives in step 2 (visLogic.py)."""
    pass


def on_reset_pressed():
    """Placeholder: real Reset behavior arrives in step 2 (visLogic.py)."""
    pass
