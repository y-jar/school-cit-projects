# SimpleBankOrderly - Test Results Log
Version: 1.0 | Last run: 2026-09-18 12:09 | Runner: `python3 test_bank.py` | **13/13 passed**

Tests 1-7.5 mirror the PDS section 15 testing plan; tests 8-11 are extra
"try to break it" cases per the professor's instructions.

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

## Final data file state after the run
```
accounts.txt:
1000,Doe,John,A,600.00
1001,j,park,h,2100.00

transactions.txt:
1000,500.00,Deposit,500.00,2026-09-18 12:09:59   (initial deposit on creation)
1000,0.00,Invalid Transaction,500.00,2026-09-18 12:09:59   (test 2 "abc")
1000,0.00,Invalid Transaction,500.00,2026-09-18 12:09:59   (test 3 -$50)
1000,100.00,Deposit,600.00,2026-09-18 12:09:59   (test 4)
1001,100.00,Deposit,100.00,2026-09-18 12:09:59   (test 6.5 initial deposit)
1001,2000.00,Deposit,2100.00,2026-09-18 12:09:59  (test 7.5)
1000,0.00,Invalid Transaction,600.00,2026-09-18 12:09:59   (test 11 $0)
```

## Notes / Limitations
- Automated tests run headless against the logic layers (Customer, AccountStore,
  TransactionLog, BankService, pure form helpers). GUI clicking still needs a
  manual pass with screenshots; tkinter is not installed in this dev environment.
- Invalid input attempts are logged as `Invalid Transaction` with amount 0.00
  (per PDS section 9 pseudocode). Insufficient-funds and simultaneous-attempt
  errors are shown to the user but not logged (matches the PDS pseudocode).
- The runner deletes and recreates accounts.txt / transactions.txt first so expected
  account numbers (1000, 1001) are reproducible on every run.
