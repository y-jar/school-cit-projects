to run: python3 bank_gui.py
to run tests (pytest): nix-shell --run "python3 -m pytest test_bank.py -v"
to run tests (no nix-shell): python3 test_bank.py
to init the database table: nix-shell --run "python3 db_store.py --init"
to migrate the legacy accounts.txt: nix-shell --run "python3 db_store.py --migrate"
to bundle: git bundle create project.bundle --all
to unbundle: git clone project.bundle simple-bank-app
to verify the bundle: git bundle verify project.bundle

Modules (v1.7.0):
    customer.py        -> domain: Customer + validators + input limits
    bank_store.py      -> file persistence (AccountStore/TransactionLog) + BankService
    db_store.py        -> MySQL persistence (MySqlAccountStore) + DB-first factory
    theme.py           -> palette registry (Gruvbox/Cloud Blue) + theme persistence
    bank_controller.py -> headless form state + button logic (no tkinter)
    bank_gui.py        -> tkinter view over the controller
    test_bank.py       -> pytest suite (66 tests; DB tests skip without MySQL)

Storage (week 6): customer name/address/account number/balance live in the
MySQL `customers` table (see docjar/notebin/wk6/mysql-setup.txt); the
transaction audit trail stays in transactions.txt. accounts.txt has been
migrated into the database and retired (git history keeps the original). The
file-backed AccountStore remains a full-field fallback (6-field records,
address included) used automatically when MySQL is unavailable.

v1.6.0 features:
    - Update Account button beside Create Account (Existing User mode, loaded
      account only): saves edited names + address via the store's update_account
      (a parameterised SQL UPDATE on MySQL).
    - Customer Lookup auto-loads every account alphabetically (last, then first)
      and filters live in one Filter box.

v1.7.0 features (theming):
    - theme.py holds a palette registry: Gruvbox (dark, default) and Cloud Blue.
      Every themed widget is painted through a registered painter, so the in-app
      Theme toggle in the side Menu recolours the open windows live.
    - History rows are colour-tagged: COMPLETED green, FAILED red, CTR orange.
    - The chosen theme is remembered in .bank_theme (gitignored). An unknown
      name falls back to Gruvbox. BANK_THEME=<name> overrides for one launch
      without changing the saved preference.
