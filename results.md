# SimpleBankOrderly - Test Results Log
Version: 1.1 | Latest run: 2026-09-18 12:52 | Runner: `python3 test_bank.py` | **16/16 passed**

v1.1 changes covered by this run: money is `decimal.Decimal` end to end, the
form has ONE Amount field (the Deposit/Withdrawal radio picks direction),
`BankService.search_accounts()` powers the new Customer Lookup popup, the
Transaction History popup prompts for Account ID, Exit moved to the side
menu, and the whole UI is themed dark cloud blue (#4F587E). A GUI smoke test
inside the project `shell.nix` also passed: the main window plus all three
popups (creation, lookup, history) constructed cleanly under real tkinter.

## v1.1 run — 2026-09-18 12:52 (latest, 16/16 passed)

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
| 8 | Extra: deposit $0.10 then $0.20 into account 1000 | Exactly 600.30 on file (Decimal precision) | File balance exactly 600.30 — the float->Decimal proof (floats would drift to 600.3000000000001) | PASS |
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

## v1.0 run — 2026-09-18 12:09 (archived, 13/13 passed)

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
- Automated tests run headless against the logic layers (Customer, AccountStore,
  TransactionLog, BankService, pure form helpers). The GUI smoke test proves
  window construction only — manual clicking with screenshots is still the
  user's pass.
- Invalid input attempts are logged as `Invalid Transaction` with amount 0.00
  (per PDS section 9 pseudocode). Insufficient-funds errors are shown to the
  user but not logged (matches the PDS pseudocode).
- The runner deletes and recreates accounts.txt / transactions.txt first so
  expected account numbers (1000, 1001) are reproducible on every run — this
  also wipes any manually created accounts (e.g. the demo account 1002).
- park.jones.psd.md still describes the v1.0 two-amount-field design; the PDS
  update is being handled by the student.
