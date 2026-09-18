# SimpleBankOrderly - Test Results Log
Version: 1.3.1 | Latest run: 2026-09-18 18:32 | Runner: `python3 test_bank.py` | **20/20 passed**

v1.3.1 changes covered by this run (logic-audit hardening across all four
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
- Automated tests run headless against the logic layers; the v1.2 smoke test
  additionally verifies the mode system against live widgets by
  introspection. Manual clicking with screenshots is still the user's pass
  (messageboxes are patched out during the smoke test).
- Invalid input attempts are logged as `Invalid Transaction` with amount 0.00
  (per PDS section 9 pseudocode). Insufficient-funds errors are shown to the
  user but not logged (matches the PDS pseudocode).
- The runner deletes and recreates accounts.txt / transactions.txt first so
  expected account numbers (1000, 1001) are reproducible on every run - this
  also wipes any manually created accounts (the smoke test then creates the
  next available account with its dynamic numbering).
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
