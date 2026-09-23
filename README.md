to run: python3 bank_gui.py
to run tests (pytest): nix-shell --run "python3 -m pytest test_bank.py -v"
to run tests (no nix-shell): python3 test_bank.py
to bundle: git bundle create project.bundle --all
to unbundle: git clone project.bundle simple-bank-app
to verify the bundle: git bundle verify project.bundle

Modules (v1.4.0):
    customer.py        -> domain: Customer + validators + input limits
    bank_store.py      -> persistence (AccountStore/TransactionLog) + BankService
    bank_controller.py -> headless form state + button logic (no tkinter)
    bank_gui.py        -> tkinter view over the controller
    test_bank.py       -> pytest suite (41 tests)
