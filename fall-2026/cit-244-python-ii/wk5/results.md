# SimpleBankOrderly - Test Results Log
Version: 1.9.0 | Latest run: 2026-10-11 | Runner: `nix-shell --run "python3 -m pytest -v"` | **176/176 passed**

## v1.9.0 run - 2026-10-11 (latest, 176/176 passed)

v1.9.0 adds the week-7 Flask web interface (app.py + templates) over the SAME
BankService the tkinter GUI uses, plus the account-delete and balance-snapshot
recovery work it depends on. The web routes are thin - no business logic lives
in app.py, so the desktop and web front ends share one implementation. 13 tests
were added (4 service/snapshot + 9 Flask checklist/edit); all 163 v1.8.0 tests
still pass.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| W | Flask web | `GET /` list; `GET /search?q=Smith` returns BOTH matches; POST deposit -> new balance on detail; over-balance withdrawal rejected; POST delete removes from list/search + logs `DELETE`; `balances.txt` reflects remaining accounts; GET/POST edit prefill/update/inline-error | PASS |
| D | Account delete | service removes account + writes `DELETE` audit line; missing account graceful; file store raises StorageError | PASS |
| S | Balance snapshot | `balances.txt` mirrors create/transaction/delete; injected clock -> frozen timestamp | PASS |
| H | DB read hygiene | `read_all_accounts`/`find_account`/`next_account_number` commit after SELECT so a lingering read can no longer block a later `DROP TABLE` across connections | PASS |

## v1.8.0 run - 2026-09-30 (archived, 163/163 passed)

v1.8.0 is the security/robustness testing audit. Shared fixtures moved to
`conftest.py` (helpers/factories in `bank_test_helpers.py`) and a new
`test_audit.py` covers SQL injection, connection drops, DB constraints, amount
parsing, decimal precision, and concurrency races. The 66 v1.7.0 tests still
pass; 97 new audit tests were added (many parametrized).

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| A | SQL injection | table-name payloads rejected; injected name value stored literally, table survives; service lookup rejects `"1000 OR 1=1"`; filter/search payloads inert | PASS |
| B | Connection drops | stub-store failures return `STORAGE_ERROR_MESSAGE`; mysql IntegrityError -> StorageError; OperationalError -> reconnect+retry once -> else ConnectionLostError; build_default fallback warns; live KILL survived/graceful | PASS |
| C | DB constraints | duplicate PK, NOT NULL, over-long name/address, negative balance INSERT/UPDATE all -> StorageError; `chk_<table>_balance_nonneg` present; NULL middle round-trips; app rejects >64-char names | PASS |
| D | Amount/GUI edges | 21 rejection cases (`NaN`/`Infinity`/`$100`/`1,000`/`0.005`/`1e999`/30-digit/...), 11 acceptance cases, limit boundary, unicode digits, None amount, invalid type, non-numeric lookups | PASS |
| E | Decimal precision | `0.30-0.10-0.10==0.10`; 100x$0.01==$1.00; `as_money(0.1+0.2)==0.30`; balances are Decimal; random-sequence invariant on file | PASS |
| F | Races | two threads $500-$100->$300 (no lost update); 10 concurrent $100 withdrawals -> exactly 5 succeed, balance $0; stale double-controller rejected; MySQL two-connection FOR UPDATE -> $300 | PASS |

### v1.8.0 live schema upgrade (real `bank` database)
```
$ nix-shell --run "python3 db_store.py --init --upgrade-schema"
Ensured table `customers` and its non-negative balance CHECK.

$ mysql ... -e "SHOW CREATE TABLE customers\G"
  `balance` decimal(12,2) NOT NULL DEFAULT '0.00',
  CONSTRAINT `chk_customers_balance_nonneg` CHECK ((`balance` >= 0))
```

### v1.8.0 audit findings -> resolutions
| # | Finding | Resolution |
|---|---------|------------|
| 1 | table name only `isalnum()`-checked (accepted `1foo`) | strict `^[A-Za-z_][A-Za-z0-9_]*$` + tests |
| 2 | mid-run mysql errors crashed the GUI callback | error translation + one reconnect/retry + `StorageError`/`ConnectionLostError`; BankService/controller return messages |
| 3 | signed balance column allowed negatives | `CHECK (balance >= 0)` + `ensure_constraints()`/`--upgrade-schema` |
| 4 | malformed file line raised out of lookup | malformed 6-field lines skipped |
| 5 | read-modify-write race (lost update) | atomic `apply_transaction` (SELECT ... FOR UPDATE / thread lock) |
| 6 | over-long name hit MySQL `DataError` | app-level 64-char name validation |

## v1.7.0 run - 2026-09-30 (archived, 66/66 passed)

v1.7.0 moves the palette into `theme.py` (a selectable registry: Gruvbox dark by
default, Cloud Blue kept) and repaints every themed widget live from an in-app
Theme toggle. The 59 v1.6.0 tests still pass; 7 new tests cover the registry,
persistence, per-line history tags, and the live toggle.

| Test | Scenario | Expected | Actual | Pass |
|------|----------|----------|--------|------|
| 58 every_theme_defines_the_same_roles | Both palettes vs THEME_KEYS | Identical role sets, hex values | exact match, all #rrggbb | PASS |
| 59 apply_theme_mutates_the_shared_dict | Switch palette | Same dict object updated in place | id unchanged; base flips per theme | PASS |
| 60 unknown_theme_falls_back_to_gruvbox | apply_theme("No Such Theme") | Falls back to Gruvbox | resolved "Gruvbox"; THEME == Gruvbox | PASS |
| 61 history_tag_for_line | COMPLETED / FAILED / CTR / other | success / error / warning / None | CTR wins over COMPLETED; ready line None | PASS |
| 62 theme_persistence_round_trip | save then load a valid name | Round-trips; invalid refused | "Cloud Blue" round-trips; "Nope" -> False | PASS |
| 63 resolve_startup_theme_precedence | env vs saved vs default | env > saved > Gruvbox | Gruvbox, then Cloud Blue, then env Gruvbox | PASS |
| 64 gui_theme_toggle_recolors | Live window, toggle Cloud Blue/Gruvbox | Widgets recolour, state kept | base #4F587E then #282828; controller untouched | PASS |

### v1.7.0 live recolour check (nix-shell, tkinter live)
```
gruvbox  | base #282828 | label #282828 | button #504945 | hist #1d2021 | success #b8bb26
cloudblu | base #4F587E | label #4F587E | button #7B87AE | hist #3A4262 | success #7FA650
```
Every widget kind (window/root, label, button, entry, listbox, text, scrollbar)
recolours on toggle; text tags recolour too. The saved `.bank_theme` preference
persisted across separate processes during testing (then cleared so the app
ships on the Gruvbox default).

## v1.6.0 run - 2026-09-30 (archived, 59/59 passed)

v1.6.0 adds the Update Account button and the auto-loading, filterable,
alphabetically sorted Customer Lookup. The file store record is now 6 fields
(address included) so the fallback persists every field and Update Account works
identically on the file store and MySQL. The 51 v1.5.0 tests still pass; 8 new
tests cover update + lookup.

| Test | Scenario | Expected | Actual | Pass |
|------|----------|----------|--------|------|
| 50 file_update_account_persists_fields | Edit names + address on the file store | Saved, balance kept | line `1000,Doe,Jonathan,B,2 Elm St,500.00` | PASS |
| 51 update_account_validation | Bad name / long address / unknown id | All rejected | names error; address error; "Account ID not found" | PASS |
| 52 controller_update_requires_loaded_account | Update with nothing loaded | Error, no write | "Load an account before updating" | PASS |
| 53 controller_update_account_success | Loaded account, edit address | Saved + echoed | info "updated"; state + lookup show "9 Oak Ave" | PASS |
| 54 db_update_account_fields | UPDATE names + address on MySQL | Changed, balance kept | "Jonathan B Doe", "2 Elm St", balance 500.00 | PASS |
| 55 list_accounts_alphabetically | Roster with mixed-case last names | Sorted last, then first | ["adams","Baker","Zephyr"] | PASS |
| 56 filter_accounts | Substring by name / account # / blank / miss | Filtered, ordered | blank->all; "doe"->1000; "1002"->1002; "zzz"->[] | PASS |
| 57 lookup_dialog_autoloads_alphabetically | Dialog smoke over 2 accounts | Auto-loads A-Z, or SKIP headless | [1000, 1001]; constructed live | PASS |

### v1.6.0 live check (nix-shell, real `bank` database)
```
Alphabetical roster:
  1000 John A Doe | PLEASECHANGEME | 611.30
  1001 park h j    | PLEASECHANGEME | 2100.00
  1002 Ann Lee     | PLEASECHANGEME | 75.00
before: Ann Lee | PLEASECHANGEME
update ok: True | msg: Account 1002 updated for Ann Lee | new address: 123 Demo St
reverted: True | final: PLEASECHANGEME
```
The DB tests still use a throwaway `customers_test` table; the real `customers`
table was confirmed byte-identical before and after a full run.

## v1.5.0 run - 2026-09-30 (archived, 51/51 passed)

v1.5.0 is the week 6 MySQL integration. Customer name, address, account number,
and balance now live in the MySQL `customers` table via `db_store.py`'s
`MySqlAccountStore` (a drop-in replacement for `AccountStore`); the transaction
audit trail stays in `transactions.txt`. accounts.txt was migrated and retired.
The 41 v1.4.0 tests are unchanged and still pass; 10 new tests cover the address
field and the database store.

| Test | Scenario | Expected | Actual | Pass |
|------|----------|----------|--------|------|
| 40 address_defaults_to_placeholder | Create an account with no address | Customer.address == "PLEASECHANGEME" | DEFAULT_ADDRESS stored on the Customer | PASS |
| 41 address_is_kept_on_the_created_customer | Create with a typed address | Address rides on the Customer | "12 Cherry Lane" on the created Customer | PASS |
| 42 address_too_long_is_rejected | Address longer than the 255 column | Blocked, nothing written | "Address must be 255 characters or fewer"; no record | PASS |
| 43 controller_forwards_address | Inline create with form address | Form address reaches create_account | state.address "9 Oak Ave"; account "1000" | PASS |
| 44 db_schema_has_required_columns | SHOW COLUMNS on customers | All 6 required columns present | account_number/last/first/middle/address/balance present | PASS |
| 45 db_add_and_find | add_customer then find_account | Same fields returned | "John A Doe", address "1 Main St", balance 500.00 | PASS |
| 46 db_next_account_number | Empty table then one insert | STARTING then MAX+1 | 1000 on empty; 1001 after insert | PASS |
| 47 db_update_balance | Update to 612.34 | Exact Decimal persisted | find_account -> 612.34 | PASS |
| 48 db_migration_defaults_address | Migrate a 2-line legacy file | Rows inserted with placeholder address | 2 migrated; 1001 -> PLEASECHANGEME, "park h j" | PASS |
| 49 db_service_end_to_end | BankService over MySQL store: create + deposit | Full flow on the DB | account 1000; deposit -> 600.00 in DB | PASS |

### v1.5.0 live migration (nix-shell, real `bank` database)
```
$ nix-shell --run "python3 db_store.py --init --migrate"
Ensured table `customers`.
Migrated 3 account(s) from accounts.txt.

$ mysql --socket=/run/mysqld/mysqld.sock bank -e "SELECT * FROM customers;"
1000  John  A  Doe   PLEASECHANGEME  722.30
1001  park  h  j     PLEASECHANGEME  2100.00
1002  Ann        Lee PLEASECHANGEME  75.00
```
The DB tests run against a throwaway `customers_test` table (created and dropped
by the fixture) and SKIP cleanly when mysql-connector-python or the server is
unavailable, so the file-backed suite stays green on any machine.

v1.4.0 is the assignment's testability rewrite. The old hand-rolled runner
(`main()` printing a table of `(bool, summary)` tuples and deleting the
repo's own data files) became a real pytest suite with fixtures, and the
main-window button logic moved out of tkinter into `bank_controller.py` so
it can be tested headless. Details:

- **pytest + fixtures + tmp_path.** Every test gets its own `BankHarness`
  (AccountStore/TransactionLog over `tmp_path`), so tests are isolated and
  the repo's `accounts.txt` / `transactions.txt` are never deleted or
  touched. The old order-coupled sequence (test 8 needing balances built by
  tests 4/6.5/7.5) is gone - each test sets up its own precondition.
- **Injected clock.** `TransactionLog`/`BankService` take `clock=datetime.now`
  and tests pass `FakeClock(2026-01-02 03:04:05)`, so log timestamps are
  asserted exactly rather than being whatever the wall clock said.
- **Passive-view GUI.** `SimpleBankApp` no longer makes decisions: handlers
  read widgets -> `BankFormController` -> write state -> show the returned
  `ViewUpdate`. The New/Existing mode rules, Clear/Reset, inline creation,
  timestamping, and error branch are all covered with no display.
- **Input limits (professor's $10k note).** `MAX_TRANSACTION_AMOUNT` caps a
  single amount at $10,000.00; `REPORTING_THRESHOLD` triggers a Currency
  Transaction Report note at exactly $10,000. Both are pure predicates in
  `customer.py` and are tested.
- **Edge cases called out.** Every call can now raise? No - tests 17/18/19
  prove `1e999`, `0.001`, and `$10,000.01` are clean rejections with the
  balance untouched and the attempt logged.

## v1.4.0 run - 2026-09-22 (latest, 41/41 passed)

| Test | Scenario | Expected | Actual | Pass |
|------|----------|----------|--------|------|
| 1 create_account_john | Create account (John, A, Doe, +$500) | ID 1000 written to accounts.txt | `1000,Doe,John,A,500.00` | PASS |
| 2 nonnumeric_deposit | "abc" in the amount field | Error + transaction blocked | "Please enter numeric values only"; balance 500.00 | PASS |
| 3 negative_withdrawal | Withdrawal of -$50 | Error + transaction blocked | "Amount must be greater than zero"; balance 500.00 | PASS |
| 4 deposit_100 | Deposit $100 into account 1000 | Balance reflects +$100 | 600.00 on file; log `1000,100.00,Deposit,600.00` | PASS |
| 5 overdraft | Withdraw $1000 from account 1000 (balance $600) | Insufficient funds | "Insufficient funds available"; balance 600.00 | PASS |
| 6 clear_button | Clear with "50" in the amount field | Amount cleared, others kept | amount ""; First Name "John" kept | PASS |
| 6.5 create_account_park | Create account (park, h, j, +$100) | Account 1001, balance 100 | `1001,j,park,h,100.00` | PASS |
| 7 reset_button | Reset a full form | Free-text fields blank, radios defaulted | 6 fields ""; user_mode Existing; type Deposit | PASS |
| 7.5 deposit_after_reset | Deposit $2000 into account 1001 | Processes normally | balance 2100.00; log `...,2000.00,Deposit,2100.00` | PASS |
| 8 decimal_precision | Deposit $0.10 then $0.20 into account 1000 | Exactly 600.30 | 600.30 on file (float->Decimal proof) | PASS |
| 9 invalid_name_on_creation | Name "J0hn" | Blocked, letters only | rejected; still only 1 record | PASS |
| 10 unknown_account | Transaction on account 9999 | Account ID not found | "Account ID not found" | PASS |
| 11 zero_deposit | $0 deposit | Blocked | "Amount must be greater than zero"; balance 500.00 | PASS |
| 12 search_by_last_name | Search "Doe" | Account 1000 ranked first | top 1000, score 80 | PASS |
| 13 search_by_id_and_first_name | Search "1001" and "park" | Account 1001 on top | 1001 score 100 / 1001 score 70 | PASS |
| 14 search_no_match | Search "zzz" and blank | Empty lists, no crash | both `[]` | PASS |
| 15 user_mode_widget_states | New/Existing mode mapping | New: editable+create; Existing: reverse | exact dicts match | PASS |
| 16 optional_middle_name | Create "Ann Lee" with blank middle | Empty middle field, no double space | `1002,Lee,Ann,,75.00`; `"Ann Lee"`; digits rejected | PASS |
| 17 huge_amount | "1e999" in the amount field | Clean "too large" rejection | "Amount is too large to process"; balance 500.00; attempt logged | PASS |
| 18 sub_cent_amount | "0.001" in the amount field | Clean "minimum $0.01" rejection | "Minimum amount is $0.01"; balance 500.00; attempt logged | PASS |
| 19 single_transaction_over_limit | Deposit "$10,000.01" | Blocked by the single-amount cap | "Amount exceeds the maximum transaction limit of $10,000.00"; logged | PASS |
| 20 reporting_threshold_triggers_ctr | Deposit exactly "$10,000" | Allowed + CTR note | balance 10500.00; message ends with the CTR note | PASS |
| 21 initial_deposit_over_limit | Create account with "$10,000.01" | Blocked | rejected; no record written | PASS |
| 22 initial_deposit_at_limit_reports | Create account with "$10,000" | Allowed + CTR note | balance 10000.00; CTR note in message | PASS |
| 23 injected_clock_is_used | Create an account with FakeClock | Exact frozen timestamp on file | log ends `2026-01-02 03:04:05` | PASS |
| 24 whitespace_amount_is_trimmed | Deposit `"  100  "` | Accepted as $100 | balance 600.00 | PASS |
| 25 withdraw_exact_balance_allowed | Withdraw the exact balance | Allowed | balance 0.00 | PASS |
| 26 case_insensitive_search | Search "dOe" | Matches like "Doe" | top match 1000 | PASS |
| 27 controller_update_transaction | Controller Update with $100 | History + balance + clear | `...-Deposit-100-COMPLETED`; balance "600.00"; amount "" | PASS |
| 28 controller_update_error | Controller Update with empty amount | Error + FAILED row | "Enter an amount before updating"; row ends FAILED | PASS |
| 29 controller_create_inline_account | Inline create (Ann Lee, $250) | Keeps data, flips mode | account "1000"; mode Existing; balance "250.00" | PASS |
| 30 controller_create_inline_account_error | Inline create with "J0hn" | Error, stay in New User | error returned; mode New User | PASS |
| 31 set_user_mode_blanks_draft_balance | Leave New User, no loaded account | Draft balance blanked | balance "" | PASS |
| 32 set_user_mode_keeps_loaded_balance | Flip modes with a loaded account | Real balance kept | balance "500.00" | PASS |
| 33 controller_clear_and_reset | Controller Clear then Reset | Clear targeted, Reset full | amount "" then all fields ""; loaded None | PASS |
| 34 controller_load_customer | Load a real customer | Form filled, Existing mode | account "1000"; balance "500.00"; loaded 1000 | PASS |
| 35 format_history_line | PDS section 4 row format | Exact string, blank amount -> 0.00 | matches | PASS |
| 36 parse_positive_amount_limit | Validator with a ceiling | At limit ok; over limit rejected | 10000.00 ok; 10000.01 "maximum" | PASS |
| 37 bank_gui_reexports_helpers | Old imports from bank_gui | Still resolve | modes/helpers equal bank_controller | PASS |
| 38 tests_write_to_tmp_not_repo | Isolation guarantee | Data files under tmp_path | account + log files in tmp_path | PASS |
| 39 gui_view_constructs | Real window over injected service | Builds, or SKIP headless | constructed; controller wired | PASS |

### v1.4.0 view-handler smoke test (run inside `nix-shell`, tkinter live)
Beyond the pytest suite, the refactored tkinter handlers were driven live with
`messagebox` stubbed: New-User draft balance blanks on flip to Existing while
names are kept; inline creation writes `1000,Ann,Lee,...`; Update deposits
$100 then $10,000 (CTR info popup) then rejects $10,000.01 (error popup);
Clear and Reset behave. All assertions passed. Dialog calls recorded:
`Account 1000 created for Ann Lee`, `Deposit of $10000.00 completed |
Currency Transaction Report (CTR) required`, `Amount exceeds the maximum
transaction limit of $10,000.00`.

### v1.3.1 changes (logic-audit fixes across the Python files)

Amounts too large to quantize within the decimal context's 28-digit
precision ("1e999", 30+ digit numbers) are now a clean "Amount is too large
to process" rejection instead of an uncaught InvalidOperation crashing the
button callback; sub-cent amounts ("0.001") that round to $0.00 are rejected
up front with "Minimum amount is $0.01" instead of being mislabeled "must be
greater than zero" by the Customer layer - and both failed attempts now land
in the transaction log; Customer.deposit/withdraw guard their arithmetic
against the same overflow; the GUI's transaction type radios get an explicit
initial styling call (the default-selected Deposit toggle used to render
light-text-on-light-selectcolor on first paint); TIMESTAMP_FORMAT and
TRANSACTION_TYPES are shared constants instead of duplicated literals
across modules.

## v1.3.1 run - 2026-09-18 18:32 (latest, 20/20 passed)

| Test Case | Input | Expected Result | Actual Result | Pass |
|-----------|-------|-----------------|---------------|------|
| 1 | Create account (John, A, Doe, +$500 initial) | Recorded in accounts.txt with ID 1000 | Account 1000 created; record `1000,Doe,John,A,500.00` | PASS |
| 2 | "abc" in the amount field | Error message + transaction blocked | "Please enter numeric values only"; balance stayed 500.00 | PASS |
| 3 | Withdrawal of -$50 | Error message + transaction blocked | "Amount must be greater than zero"; balance stayed 500.00 | PASS |
| 4 | Deposit $100 into account 1000 | Balance reflects +$100 | Balance 600.00 in accounts.txt; log `1000,100.00,Deposit,600.00` | PASS |
| 5 | Withdraw $1000 from account 1000 (balance $600) | Insufficient funds error | "Insufficient funds available"; balance stayed 600.00 | PASS |
| 6 | Clear button with 50 in the amount field | Amount field cleared, others kept | Amount field blank; First Name kept (Clear is targeted) | PASS |
| 6.5 | Create account (park, h, j, +$100 initial) | Account created, balance 100 | Account 1001 created; record `1001,j,park,h,100.00` | PASS |
| 7 | Reset button with a full form | All fields cleared for new customer | All 8 form fields blank (user_mode included) | PASS |
| 7.5 | After reset: deposit $2000 into account 1001 | Transaction processes normally | Balance 2100.00; log `1001,2000.00,Deposit,2100.00` | PASS |
| 8 | Extra: deposit $0.10 then $0.20 into account 1000 | Exactly 600.30 on file (Decimal precision) | File balance exactly 600.30 - the float->Decimal proof | PASS |
| 9 | Extra: create account with name "J0hn" | Blocked, letters only in names | "First and Last names are required (letters only)"; still only 2 records on file | PASS |
| 10 | Extra: transaction on account 9999 | Account ID not found | "Account ID not found" | PASS |
| 11 | Extra: $0 deposit | Blocked, positive values only | "Amount must be greater than zero"; balance stayed 600.30 | PASS |
| 12 | Extra: search "Doe" (lookup popup logic) | Account 1000 ranked first | Top match account 1000, score 80 (exact last name) | PASS |
| 13 | Extra: search "1001" and "park" | Account 1001 on top | "1001" -> account 1001 (score 100); "park" -> account 1001 (score 70) | PASS |
| 14 | Extra: search "zzz" and a blank query | Empty result lists, nothing crashes | Both queries returned empty lists | PASS |
| 15 | Extra: Customer Status mode mapping (v1.2) | New User greys transactions + enables Create; Existing reverses | New User -> balance editable, Create on, transactions off; Existing -> exact inverse | PASS |
| 16 | Extra: create account with NO middle name (v1.3) | Created with empty middle field; provided middles still letters-only | Account 1002 "Ann Lee" created; record `1002,Lee,Ann,,75.00`; search "Ann Lee" finds it; middle "X0" rejected | PASS |
| 17 | Extra: "1e999" in the amount field (v1.3.1) | Clean rejection, balance unchanged, attempt logged | "Amount is too large to process"; balance stayed 600.30; log `1000,0.00,Invalid Transaction,600.30` | PASS |
| 18 | Extra: "0.001" in the amount field (v1.3.1) | Clean rejection, balance unchanged, attempt logged | "Minimum amount is $0.01"; balance stayed 600.30; log `1000,0.00,Invalid Transaction,600.30` | PASS |

### Data file state after the v1.3.1 run
```
accounts.txt:                       transactions.txt (last entries):
1000,Doe,John,A,600.30              1002,75.00,Deposit,75.00,2026-09-18 18:32:05     (test 16)
1001,j,park,h,2100.00               1000,0.00,Invalid Transaction,600.30,18:32:05   (test 17 "1e999")
1002,Lee,Ann,,75.00                 1000,0.00,Invalid Transaction,600.30,18:32:05   (test 18 "0.001")
```

v1.3 change covered by that run: the middle name is now OPTIONAL (deliberate
PDS section 8 deviation) - First and Last stay required, a provided middle
must still be letters only, a blank middle stores an empty field in the
5-field record (`1002,Lee,Ann,,75.00`), and full_name collapses blank parts
("Ann Lee", never a double space). Labels say "Middle Name (optional):".
The nix-shell smoke test verified the path live: the GUI's inline creation
with a blank middle wrote `1003,Case,Smoke,,50.00` and the mode system
assertions all held.

## v1.3 run - 2026-09-18 17:12 (archived, 18/18 passed)

| Test Case | Input | Expected Result | Actual Result | Pass |
|-----------|-------|-----------------|---------------|------|
| 1 | Create account (John, A, Doe, +$500 initial) | Recorded in accounts.txt with ID 1000 | Account 1000 created; record `1000,Doe,John,A,500.00` | PASS |
| 2 | "abc" in the amount field | Error message + transaction blocked | "Please enter numeric values only"; balance stayed 500.00 | PASS |
| 3 | Withdrawal of -$50 | Error message + transaction blocked | "Amount must be greater than zero"; balance stayed 500.00 | PASS |
| 4 | Deposit $100 into account 1000 | Balance reflects +$100 | Balance 600.00 in accounts.txt; log `1000,100.00,Deposit,600.00` | PASS |
| 5 | Withdraw $1000 from account 1000 (balance $600) | Insufficient funds error | "Insufficient funds available"; balance stayed 600.00 | PASS |
| 6 | Clear button with 50 in the amount field | Amount field cleared, others kept | Amount field blank; First Name kept (Clear is targeted) | PASS |
| 6.5 | Create account (park, h, j, +$100 initial) | Account created, balance 100 | Account 1001 created; record `1001,j,park,h,100.00` | PASS |
| 7 | Reset button with a full form | All fields cleared for new customer | All 8 form fields blank (user_mode included) | PASS |
| 7.5 | After reset: deposit $2000 into account 1001 | Transaction processes normally | Balance 2100.00; log `1001,2000.00,Deposit,2100.00` | PASS |
| 8 | Extra: deposit $0.10 then $0.20 into account 1000 | Exactly 600.30 on file (Decimal precision) | File balance exactly 600.30 - the float->Decimal proof | PASS |
| 9 | Extra: create account with name "J0hn" | Blocked, letters only in names | "First and Last names are required (letters only)"; still only 2 records on file | PASS |
| 10 | Extra: transaction on account 9999 | Account ID not found | "Account ID not found" | PASS |
| 11 | Extra: $0 deposit | Blocked, positive values only | "Amount must be greater than zero"; balance stayed 600.30 | PASS |
| 12 | Extra: search "Doe" (lookup popup logic) | Account 1000 ranked first | Top match account 1000, score 80 (exact last name) | PASS |
| 13 | Extra: search "1001" and "park" | Account 1001 on top | "1001" -> account 1001 (score 100); "park" -> account 1001 (score 70) | PASS |
| 14 | Extra: search "zzz" and a blank query | Empty result lists, nothing crashes | Both queries returned empty lists | PASS |
| 15 | Extra: Customer Status mode mapping (v1.2) | New User greys transactions + enables Create; Existing reverses | New User -> balance editable, Create on, transactions off; Existing -> exact inverse | PASS |
| 16 | Extra: create account with NO middle name (v1.3) | Created with empty middle field; provided middles still letters-only | Account 1002 "Ann Lee" created; record `1002,Lee,Ann,,75.00`; search "Ann Lee" finds it; middle "X0" rejected ("Middle name is optional but must be letters only") | PASS |

### Data file state after the v1.3 run + smoke test
```
accounts.txt:                       transactions.txt (last entries):
1000,Doe,John,A,600.30              1002,75.00,Deposit,75.00,2026-09-18 17:12:44  (test 16)
1001,j,park,h,2100.00               1003,50.00,Deposit,50.00,2026-09-18 17:13:12  (smoke test,
1002,Lee,Ann,,75.00                     blank middle via inline creation)
1003,Case,Smoke,,50.00
```

## v1.2 run - 2026-09-18 16:12 (archived, 17/17 passed)

| Test Case | Input | Expected Result | Actual Result | Pass |
|-----------|-------|-----------------|---------------|------|
| 1 | Create account (John, A, Doe, +$500 initial) | Recorded in accounts.txt with ID 1000 | Account 1000 created; record `1000,Doe,John,A,500.00` | PASS |
| 2 | "abc" in the amount field | Error message + transaction blocked | "Please enter numeric values only"; balance stayed 500.00 | PASS |
| 3 | Withdrawal of -$50 | Error message + transaction blocked | "Amount must be greater than zero"; balance stayed 500.00 | PASS |
| 4 | Deposit $100 into account 1000 | Balance reflects +$100 | Balance 600.00 in accounts.txt; log `1000,100.00,Deposit,600.00` | PASS |
| 5 | Withdraw $1000 from account 1000 (balance $600) | Insufficient funds error | "Insufficient funds available"; balance stayed 600.00 | PASS |
| 6 | Clear button with 50 in the amount field | Amount field cleared, others kept | Amount field blank; First Name kept (Clear is targeted) | PASS |
| 6.5 | Create account (park, h, j, +$100 initial) | Account created, balance 100 | Account 1001 created; record `1001,j,park,h,100.00` | PASS |
| 7 | Reset button with a full form | All fields cleared for new customer | All 8 form fields blank (user_mode included, v1.2) | PASS |
| 7.5 | After reset: deposit $2000 into account 1001 | Transaction processes normally | Balance 2100.00; log `1001,2000.00,Deposit,2100.00` | PASS |
| 8 | Extra: deposit $0.10 then $0.20 into account 1000 | Exactly 600.30 on file (Decimal precision) | File balance exactly 600.30 the float->Decimal proof | PASS |
| 9 | Extra: create account with name "J0hn" | Blocked, letters only in names | "First, Middle, and Last names are required (letters only)"; still only 2 records on file | PASS |
| 10 | Extra: transaction on account 9999 | Account ID not found | "Account ID not found" | PASS |
| 11 | Extra: $0 deposit | Blocked, positive values only | "Amount must be greater than zero"; balance stayed 600.30 | PASS |
| 12 | Extra: search "Doe" (lookup popup logic) | Account 1000 ranked first | Top match account 1000, score 80 (exact last name) | PASS |
| 13 | Extra: search "1001" and "park" | Account 1001 on top | "1001" -> account 1001 (score 100); "park" -> account 1001 (score 70) | PASS |
| 14 | Extra: search "zzz" and a blank query | Empty result lists, nothing crashes | Both queries returned empty lists | PASS |
| 15 | Extra: Customer Status mode mapping (v1.2) | New User greys transactions + enables Create; Existing reverses | New User -> balance editable, Create on, transactions off; Existing -> exact inverse | PASS |

### Data file state after the v1.2 run + smoke test
```
accounts.txt:                       transactions.txt (last entry):
1000,Doe,John,A,600.30              1002,50.00,Deposit,50.00,2026-09-18 16:12:27
1001,j,park,h,2100.00               (the smoke test's inline-creation account)
1002,Case,Smoke,Test,50.00
```

### v1.2.1 visual patch hover highlight (2026-09-18)
THEME["accent_active"] changed #8D99C4 -> #5E6A99: hovered buttons and
toggle radios now go DARKER than their resting color (#7B87AE) instead of
lighter, so the light text (#E7EAF4) keeps contrast on hover. Visual-only,
no logic touched. Verification: suite re-run 17/17 passed; nix-shell smoke
test re-run OK (all windows construct, mode-system assertions hold).

## v1.1 run 2026-09-18 12:52 (archived, 16/16 passed)

| Test Case | Input | Expected Result | Actual Result | Pass |
|-----------|-------|-----------------|---------------|------|
| 1 | Create account (John, A, Doe, +$500 initial) | Recorded in accounts.txt with ID 1000 | Account 1000 created; record `1000,Doe,John,A,500.00` | PASS |
| 2 | "abc" in the amount field | Error message + transaction blocked | "Please enter numeric values only"; balance stayed 500.00 | PASS |
| 3 | Withdrawal of -$50 | Error message + transaction blocked | "Amount must be greater than zero"; balance stayed 500.00 | PASS |
| 4 | Deposit $100 into account 1000 | Balance reflects +$100 | Balance 600.00 in accounts.txt; log `1000,100.00,Deposit,600.00` | PASS |
| 5 | Withdraw $1000 from account 1000 (balance $600) | Insufficient funds error | "Insufficient funds available"; balance stayed 600.00 | PASS |
| 6 | Clear button with 50 in the amount field | Amount field cleared, others kept | Amount field blank; First Name kept (Clear is targeted) | PASS |
| 6.5 | Create account (park, h, j, +$100 initial) | Account created, balance 100 | Account 1001 created; record `1001,j,park,h,100.00` | PASS |
| 7 | Reset button with a full form | All fields cleared for new customer | All 7 form fields blank | PASS |
| 7.5 | After reset: deposit $2000 into account 1001 | Transaction processes normally | Balance 2100.00; log `1001,2000.00,Deposit,2100.00` | PASS |
| 8 | Extra: deposit $0.10 then $0.20 into account 1000 | Exactly 600.30 on file (Decimal precision) | File balance exactly 600.30 the float->Decimal proof (floats would drift to 600.3000000000001) | PASS |
| 9 | Extra: create account with name "J0hn" | Blocked, letters only in names | "First, Middle, and Last names are required (letters only)"; still only 2 records on file | PASS |
| 10 | Extra: transaction on account 9999 | Account ID not found | "Account ID not found" | PASS |
| 11 | Extra: $0 deposit | Blocked, positive values only | "Amount must be greater than zero"; balance stayed 600.30 | PASS |
| 12 | Extra: search "Doe" (lookup popup logic) | Account 1000 ranked first | Top match account 1000, score 80 (exact last name) | PASS |
| 13 | Extra: search "1001" and "park" | Account 1001 on top | "1001" -> account 1001 (score 100, exact ID); "park" -> account 1001 (score 70, exact first name) | PASS |
| 14 | Extra: search "zzz" and a blank query | Empty result lists, nothing crashes | Both queries returned empty lists | PASS |

### Final data file state after the v1.1 run
```
accounts.txt:
1000,Doe,John,A,600.30
1001,j,park,h,2100.00

transactions.txt:
1000,500.00,Deposit,500.00,2026-09-18 12:52:12     (initial deposit on creation)
1000,0.00,Invalid Transaction,500.00,2026-09-18 12:52:12   (test 2 "abc")
1000,0.00,Invalid Transaction,500.00,2026-09-18 12:52:12   (test 3 -$50)
1000,100.00,Deposit,600.00,2026-09-18 12:52:12     (test 4)
1001,100.00,Deposit,100.00,2026-09-18 12:52:12     (test 6.5 initial deposit)
1001,2000.00,Deposit,2100.00,2026-09-18 12:52:12   (test 7.5)
1000,0.10,Deposit,600.10,2026-09-18 12:52:12       (test 8, Decimal proof)
1000,0.20,Deposit,600.30,2026-09-18 12:52:12       (test 8, Decimal proof)
1000,0.00,Invalid Transaction,600.30,2026-09-18 12:52:12   (test 11 $0)
```

### v1.1 notes
- Old v1.0 test 8 (both amount boxes filled) is retired: the single Amount
  field makes a simultaneous deposit+withdrawal impossible by design, so the
  case was replaced with the Decimal precision proof (new test 8).
- GUI smoke test (inside `nix-shell shell.nix`): main + account creation +
  customer lookup + transaction history windows all constructed, and the
  lookup search ran live against account 1000. Manual clicking/screenshots
  still needed for the CherryTree node.

## v1.0 run 2026-09-18 12:09 (archived, 13/13 passed)

| Test Case | Input | Expected Result | Actual Result | Pass |
|-----------|-------|-----------------|---------------|------|
| 1 | Create account (John, A, Doe, +$500 initial) | Recorded in accounts.txt with ID 1000 | Account 1000 created; record `1000,Doe,John,A,500.00` | PASS |
| 2 | "abc" in deposit field | Error message + transaction blocked | "Please enter numeric values only"; balance stayed 500.00 | PASS |
| 3 | -$50 in withdrawal field | Error message + transaction blocked | "Amount must be greater than zero"; balance stayed 500.00 | PASS |
| 4 | Deposit $100 into account 1000 | Balance reflects +$100 | Balance 600.00 in accounts.txt; log `1000,100.00,Deposit,600.00` | PASS |
| 5 | Withdraw $1000 from account 1000 (balance $600) | Insufficient funds error | "Insufficient funds available"; balance stayed 600.00 | PASS |
| 6 | Clear button with 50 in deposit field | Deposit field cleared | Deposit field blank; other fields kept (Clear is targeted) | PASS |
| 6.5 | Create account (park, h, j, +$100 initial) | Account created, balance 100 | Account 1001 created; record `1001,j,park,h,100.00` | PASS |
| 7 | Reset button with a full form | All fields cleared for new customer | All 8 form fields blank | PASS |
| 7.5 | After reset: deposit $2000 into account 1001 | Transaction processes normally | Balance 2100.00; log `1001,2000.00,Deposit,2100.00` | PASS |
| 8 | Extra: BOTH deposit and withdrawal boxes filled | Blocked, no simultaneous transactions | "Cannot process a deposit and withdrawal at the same time" | PASS |
| 9 | Extra: create account with name "J0hn" | Blocked, letters only in names | "First, Middle, and Last names are required (letters only)"; still only 2 records on file | PASS |
| 10 | Extra: transaction on account 9999 | Account ID not found | "Account ID not found" | PASS |
| 11 | Extra: $0 deposit | Blocked, positive values only | "Amount must be greater than zero" | PASS |

## Notes / Limitations (current)
- v1.8.0 failure handling: the reconnect+retry is deliberately SINGLE-shot; a
  persistent outage surfaces `ConnectionLostError`, which the service turns into
  "Database unavailable - please try again". A connection injected by a test
  cannot be reconnected (no config), so a drop there fails closed.
- v1.8.0 concurrency: races are prevented per-transaction via row locks; true
  multi-threaded use of one shared connection is still not supported (the tests
  use the store's own lock, and two connections for the DB case). The GUI is
  single-threaded (tkinter), so real races only arise from programmatic use.
- v1.8.0 constraints: `CHECK (balance >= 0)` is enforced by MySQL 8.4; the live
  `customers` table was upgraded in place. Adding the constraint would fail if a
  pre-existing row were negative (none were).
- v1.8.0 audit tests: DB-backed tests self-skip without mysql-connector-python
  or the server; the GUI/theme smoke tests self-skip without a display. The full
  suite is green headless (163/163) because of these guards.
- v1.7.0 theming: palette data/persistence live in theme.py (tkinter-free and
  unit-tested); the widget painting/painters live in bank_gui. Live switching
  relies on the widget registry - a widget not built through the themed
  factories would not be repainted, so all widgets go through them.
- v1.7.0 theming limits: the OS window title bar/decorations and the native
  `messagebox` dialogs cannot be themed (they would need custom Toplevel dialogs).
  Classic `tk.Scrollbar` colours (bg/troughcolor) may be ignored by the OS on
  some platforms (notably macOS). Focus ring colour only shows while an entry
  has focus and `highlightthickness > 0` (it is 1 here).
- v1.7.0 preference: the chosen theme is saved to `.bank_theme` in the working
  directory (gitignored). A read-only directory simply means the choice does not
  persist. `BANK_THEME=<name>` overrides for one launch without rewriting the
  saved file; unknown names fall back to Gruvbox.
- v1.6.0 update: the Update Account button is enabled ONLY in Existing User
  mode with a real account loaded (a pure `resolve_widget_states` flag), so it
  can never edit a new-account draft. It saves names + address; account number,
  account type, and balance are not editable this way, and no transaction-log
  entry is written (editing identity is not a money movement).
- v1.6.0 fallback: the file record is now 6 fields
  (`number,last,first,middle,address,balance`), so the offline fallback stores
  ALL fields - the earlier "address is DB-only" limitation is removed. A legacy
  5-field file is NOT auto-upgraded; import it once with
  `python3 db_store.py --migrate`.
- v1.6.0 lookup: the dialog reads the whole roster once on open and filters in
  memory, so `filter_accounts` matches account-number or full-name substrings
  and preserves the alphabetical order. Fine for a class-sized table; it is not
  paginated for very large datasets. The ranked `search_accounts()` remains
  available and tested but no longer drives the dialog.
- v1.5.0 storage: MySQL is the primary store (`db_store.MySqlAccountStore`,
  drop-in for `AccountStore`). `build_default_account_store()` falls back to
  the file-backed `AccountStore` with a warning when the driver/server is
  unavailable. The DB tests SKIP in that situation rather than fail.
- v1.5.0 address: the address is OPTIONAL in the app; a blank stores the
  "PLEASECHANGEME" placeholder so the NOT NULL column is always satisfiable.
  The file-backed fallback keeps its 5-field layout and therefore does NOT
  persist the address (a documented degraded-mode limitation); only the MySQL
  store round-trips it.
- v1.5.0 migration: accounts.txt was imported into MySQL and removed from the
  repo. The data lives in /var/lib/mysql (not in git; nightly mysqldump only).
  Recreate it in a new environment with `python3 db_store.py --init`; migrate a
  legacy file with `--migrate`.
- v1.5.0: the DB connection uses the local unix socket as OS user "jar" with no
  password (setup note section 3A). Every field is env-overridable
  (BANK_DB_SOCKET/BANK_DB_USER/BANK_DB_NAME, or BANK_DB_HOST for TCP); socket
  auth is local-only and not appropriate for anything network-facing.
- v1.4.0: the suite is pytest-based and isolated via `tmp_path`; the old
  "delete the repo's accounts.txt/transactions.txt first" behaviour is gone,
  so a manual run no longer wipes hand-made accounts. Run it with
  `pytest test_bank.py -v` (or `python3 test_bank.py`) inside `nix-shell`,
  which provides pytest and tkinter.
- v1.4.0: the GUI smoke/handler test SKIPs itself when tkinter is missing or
  there is no DISPLAY; on this machine it ran live. Manual clicking with
  screenshots is still the user's visual pass (messageboxes are patched out).
- v1.4.0 input limits: a single amount is capped at $10,000.00
  (`MAX_TRANSACTION_AMOUNT`) and exactly $10,000.00 triggers the CTR note
  (`REPORTING_THRESHOLD`). The two values are intentionally equal; the cap
  is a guard, the threshold is the reporting rule. If the professor wants
  the reporting event to be allowed ABOVE the cap, raise MAX above
  REPORTING_THRESHOLD and re-run tests 19-22.
- v1.4.0: `FORM_FIELD_NAMES` changed meaning. It now lists the six free-text
  boxes Reset blanks; `user_mode` and `transaction_type` reset to their
  defaults (Existing User / Deposit) rather than to a blank string, because
  they are radios with an inherent default.
- The v1.2/v1.3 smoke tests and v1.1-v1.3.1 run tables below are archived.
- Invalid input attempts are logged as `Invalid Transaction` with amount 0.00
  (per PDS section 9 pseudocode). Insufficient-funds errors are shown to the
  user but not logged (matches the PDS pseudocode).
- v1.3.1's two new error messages ("Amount is too large to process",
  "Minimum amount is $0.01") are not yet in PSD section 14's error table -
  add them during the pending PSD update.
- The v1.3.1 radio-startup fix (explicit initial refresh call) is verified
  by code path; a visual/nix-shell smoke pass should confirm the first-paint
  look of the default-selected Deposit toggle.
- Manual flip from New User to Existing with no loaded account blanks the
  balance display (a draft initial deposit is not a real balance); names are
  kept so nothing is re-typed.
- Account editing is deferred (per the student); account type remains
  Checking-only (deferred per the student).
- park.jones.psd.md still describes the v1.0 design; the PDS update is being
  handled by the student.
