"""GUI layer for the bank account register (steps 1 through 3).

All tkinter widget building lives here. Keystroke gates and button
behavior live in visLogic.py; the Customer class and its validation
rules live in user.py.
"""

import tkinter as tk

import visLogic

ENTRY_WIDTH = 25
BACKGROUND_COLOR = "#26292e"
SURFACE_COLOR = "#2f3338"
TEXT_COLOR = "#e8e8e8"
BUTTON_BACKGROUND_COLOR = "#3d434b"
BUTTON_HOVER_COLOR = "#4a515a"
BUTTON_TEXT_COLOR = "#e8e8e8"


def run():
    """Open the register window and hand control to tkinter's main loop."""
    root_window = tk.Tk()
    root_window.title("Bank Account Register")
    root_window.resizable(width=False, height=False)
    root_window.configure(background=BACKGROUND_COLOR)

    balance_variable = tk.StringVar(value="not registered")

    customer_fields = build_customer_frame(root_window)
    transaction_frame, transaction_fields = build_transaction_frame(
        root_window, balance_variable
    )
    status_label = build_status_label(root_window)

    register_logic = visLogic.RegisterLogic(
        customer_fields, transaction_fields, balance_variable, status_label
    )
    add_transaction_buttons(transaction_frame, register_logic)

    root_window.mainloop()


def build_customer_frame(parent_window):
    """Build the Customer Information section and return its field variables."""
    customer_frame = tk.LabelFrame(
        parent_window,
        text="Customer Information",
        background=SURFACE_COLOR,
        foreground=TEXT_COLOR,
        padx=10,
        pady=10,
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
        ("First Name", firstName, visLogic.letters_only_gate),
        ("Middle Name", middleName, visLogic.letters_only_gate),
        ("Last Name", lastName, visLogic.letters_only_gate),
        ("Account Name", accountName, None),
        ("Account Number", accountNumber, visLogic.digits_only_gate),
        ("Initial Balance", initialBalance, visLogic.positive_amount_gate),
    ]

    for row_index, (field_label, field_variable, keystroke_gate) in enumerate(
        information_fields
    ):
        add_input_field(
            customer_frame, field_label, field_variable, row_index, keystroke_gate
        )

    return {
        "firstName": firstName,
        "middleName": middleName,
        "lastName": lastName,
        "accountName": accountName,
        "accountNumber": accountNumber,
        "initialBalance": initialBalance,
    }


def build_transaction_frame(parent_window, balance_variable):
    """Build the Transactions island (balance row + amount inputs).

    Returns the frame (the buttons are added to it later) and its field
    variables.
    """
    transaction_frame = tk.LabelFrame(
        parent_window,
        text="Transactions",
        background=SURFACE_COLOR,
        foreground=TEXT_COLOR,
        padx=10,
        pady=10,
    )
    transaction_frame.pack(fill="both", expand=True, padx=10, pady=5)
    transaction_frame.columnconfigure(1, weight=1)

    balance_caption_label = tk.Label(
        transaction_frame,
        text="Current Balance",
        background=SURFACE_COLOR,
        foreground=TEXT_COLOR,
    )
    balance_caption_label.grid(row=0, column=0, sticky="e", padx=(0, 10), pady=2)

    balance_value_label = tk.Label(
        transaction_frame,
        textvariable=balance_variable,
        background=SURFACE_COLOR,
        foreground=TEXT_COLOR,
    )
    balance_value_label.grid(row=0, column=1, sticky="w", pady=2)

    depositAmount = tk.StringVar()
    withdrawalAmount = tk.StringVar()

    add_input_field(
        transaction_frame,
        "Deposit",
        depositAmount,
        row_index=1,
        keystroke_gate=visLogic.positive_amount_gate,
    )
    add_input_field(
        transaction_frame,
        "Withdrawal",
        withdrawalAmount,
        row_index=2,
        keystroke_gate=visLogic.positive_amount_gate,
    )

    return transaction_frame, {
        "depositAmount": depositAmount,
        "withdrawalAmount": withdrawalAmount,
    }


def add_transaction_buttons(parent_frame, register_logic):
    """Add the Update and Reset buttons wired to the event-handler logic."""
    update_button = tk.Button(
        parent_frame,
        text="Update",
        width=10,
        command=register_logic.on_update_pressed,
        background=BUTTON_BACKGROUND_COLOR,
        foreground=BUTTON_TEXT_COLOR,
        activebackground=BUTTON_HOVER_COLOR,
        activeforeground=BUTTON_TEXT_COLOR,
    )
    update_button.grid(row=3, column=0, sticky="e", padx=(0, 10), pady=(10, 0))

    reset_button = tk.Button(
        parent_frame,
        text="Reset",
        width=10,
        command=register_logic.on_reset_pressed,
        background=BUTTON_BACKGROUND_COLOR,
        foreground=BUTTON_TEXT_COLOR,
        activebackground=BUTTON_HOVER_COLOR,
        activeforeground=BUTTON_TEXT_COLOR,
    )
    reset_button.grid(row=3, column=1, sticky="w", pady=(10, 0))


def build_status_label(parent_window):
    """Add the full-width feedback line below both sections."""
    status_label = tk.Label(
        parent_window,
        text="Enter the account information, then press Update.",
        anchor="w",
        justify="left",
        background=BACKGROUND_COLOR,
        foreground=TEXT_COLOR,
    )
    status_label.pack(fill="x", padx=12, pady=(0, 10))
    return status_label


def add_input_field(
    parent_frame, label_text, field_variable, row_index, keystroke_gate=None
):
    """Add one label + entry row; a gate blocks invalid keystrokes when given."""
    field_label = tk.Label(
        parent_frame,
        text=label_text,
        background=SURFACE_COLOR,
        foreground=TEXT_COLOR,
    )
    field_label.grid(row=row_index, column=0, sticky="e", padx=(0, 10), pady=2)

    field_entry = tk.Entry(
        parent_frame, textvariable=field_variable, width=ENTRY_WIDTH
    )
    field_entry.grid(row=row_index, column=1, sticky="ew", pady=2)

    if keystroke_gate is not None:
        gate_callback = parent_frame.register(keystroke_gate)
        field_entry.configure(validate="key", validatecommand=(gate_callback, "%P"))
