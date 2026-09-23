# SimpleBankOrderly - Test Results Log
Version: 1.4.0 | Latest run: 2026-09-22 | Runner: `pytest test_bank.py -v` (`python3 test_bank.py` also works) | **41/41 passed**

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

## v1.3.1 run - 2026-09-18 18:32 (archived, 20/20 passed)
files): amounts too large to quantize within the decimal context's 28-digit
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
