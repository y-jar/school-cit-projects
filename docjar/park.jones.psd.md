________________________________________
Program Development Specification (PDS)
Student Name: park
Date: 9-17-26
Project Name: SimpleBankOrderly
________________________________________
1. Program Purpose
What problem does this program solve?
It will handle daily Transactions and withdrawals and basic account Managment.
Who will use this program?
Me, and a Professor
________________________________________
2. Program Description
Describe in plain English what the program will do from start to finish.
User will open app,
User enters their information in the transaction menu
User clicks update
Program enters and processes the data and shows results
User is happy
________________________________________
3. Inputs
What information must the user provide?
- Input	Data Type	Example
- They must enter:
- Firstname
- MiddleName
- LastName
- AccountID
- AccountBalance
- Transaction Type
- Ammout
- User must be limited to 10000 max. which is also the reporting threshold.


________________________________________
4. Outputs
What information will the program display or produce?
Output	Description
History results below if user clicks updateButton
will show:
“(DATE)-TRANSACTIONTYPE-AMMOUNT-COMPLEATED||FAILED"
For each entry	
	

________________________________________
5. Processing
Describe the major calculations or decisions the program must perform.
Processing Steps:
    • input validation
        ◦ name check
        ◦ datatype check
        ◦ positive value check
        ◦ invalid charicter check
        ◦ possitive withdrawls only
        ◦ single-amount limit check: no amount may exceed $10,000.00
    • make sure a user cannot process a deposit and a withdrawal simultaneously
      (structurally enforced: there is ONE Amount field, and the type radio
      picks Deposit or Withdrawal)
    • adjust the customer's balance on the selected transaction
    • pull data from file for user info
    • Currency Transaction Report (CTR): a transaction/initial deposit at or
      above $10,000.00 succeeds and is flagged as requiring a reporting process
________________________________________
6. Variables
List the variables you expect to use.
Variable Name	Data Type	Purpose
customerClass
    • first_name (String): Customer's first name.
    • middle_name (String): customer's middle name.
    • last_name (String): customer's last name.
    • address (String): customer's mailing address (v1.5.0, week 6) - stored in
      the MySQL customers table; blank keeps the "PLEASECHANGEME" placeholder.
    • account_number (Integer): unique ID for the account (starts at 1000).
    • account_type (String): type of account (Checking or something).
    • current_balance (Float/ Decimal): running balance of the account.
Transaction vars for gui
    • deposit_amount (Float / Decimal): Amount entered by the user to deposit.
    • withdrawal_amount (Float / Decimal): Amount entered by the user to withdraw.
    • transaction_type (String / Enum): selected radio button state (deposit or withdrawl).
    • initial_deposit (Float / Decimal): Starting balance during account creation.
Others needed:
    • account_file_path (String): File path for storing account info (accounts.txt).
    • transaction_file_path (String): file path for logging transactions (transactions.txt).
    • account_record (String): Formatted line ready to write to or read from the account file.
    • transaction_record (String): Formatted log entry containing account number, amount, type, and balance post-transaction.

		

________________________________________
7. Constants
List any constants that should be used.
Constant Name	Value	Purpose
    • STARTING_ACCOUNT_NUMBER 1000 The default account ID assigned to the very first account 
    • ACCOUNT_FILE_NAME "accounts.txt" The file path for reading and writing
    • LOG_FILE_NAME "transactions.txt" The file path for appending detailed history logs 
		

________________________________________
8. Validation Requirements
What input validation is required?
Examples:
•	Age must be between 0 and 120.
•	Test score must be between 0 and 100.
•	Quantity cannot be negative.
Validation Rules:
    • First Name and Last Name fields: Must not be blank/empty.
    • Middle Name: OPTIONAL (v1.3 deviation) - blank is allowed, but a provided
      middle name must still be letters only.
    • Name fields (First, Middle, Last): Must contain alphabetic characters only
    • Withdrawal amount: Must be numeric and strictly greater than zero.
    • All amount fields (initial deposit, deposit, withdrawal): Must be numeric,
      strictly greater than zero, at least $0.01, and no more than $10,000.00.
    • Amounts that require a Currency Transaction Report (at or above
      $10,000.00) are allowed and flagged, not rejected.

________________________________________
9. Program Logic
Describe the decisions the program must make.
Example:
IF average >= 90
THEN grade = A
Decision Rules:

```code logic?
IF Create Account Requested:
    IF Name fields contains non-alphabetic characters OR initial_deposit <= 0 THEN
        Show Error "Invalid Customer Information"
    ELSE
        account_number = READ_LAST_ACCOUNT_NUMBER() + 1 (or 1000 if file empty) :)
        WRITE to accounts.txt: account_number, last_name, first_name, middle_name, initial_deposit
        WRITE to transactions.txt: account_number, initial_deposit, "Deposit", initial_deposit
        CLOSE Account Creation Window

IF Update Requested:
    IF deposit_radio IS SELECTED AND deposit_amount > 0 THEN
        current_balance = current_balance + deposit_amount
        LOG_TRANSACTION(account_number, deposit_amount, "Deposit", current_balance)
    ELSE IF withdrawal_radio IS SELECTED AND withdrawal_amount > 0 THEN
        IF withdrawal_amount > current_balance THEN
            Show Error "Insufficient Funds"
        ELSE
            current_balance = current_balance - withdrawal_amount
            LOG_TRANSACTION(account_number, withdrawal_amount, "Withdrawal", current_balance)
    ELSE
        Show Error "Invalid Transaction Input"
        LOG_TRANSACTION(account_number, 0, "Invalid Transaction", current_balance)
    
    UPDATE accounts.txt WITH current_balance
    CLEAR transaction input text boxes

IF Update Account Requested (v1.6.0 -- Existing User mode + loaded account):
    IF NO account is loaded THEN
        Show Error "Load an account before updating"
    ELSE IF First/Last names invalid OR address too long THEN
        Show Error (same validators as account creation)
    ELSE
        SAVE edited first/middle/last name and address to storage
        (MySQL: UPDATE customers SET last_name, first_name, middle_name,
         address WHERE account_number = ?; file fallback rewrites the record)
        RELOAD the form from the saved account; Show Info "Account N updated"
    (Balance, account number, and account type are NOT editable here, and no
     transaction-log entry is written -- an identity edit is not a money move.)

IF Clear Requested:
    CLEAR deposit_amount and withdrawal_amount text boxes

IF Reset Requested:
    CLEAR all form text boxes (Names, Account Number, Transaction inputs,
    Account creation inputs) and restore the address placeholder
```
		


________________________________________
10. User Interface Design
Draw what the user will see.
![SimpleBankOrderlyAppMockUp(1).png](SimpleBankOrderlyAppMockUp(1).png)

Theme (v1.7.0): every colour comes from the active palette in theme.py, so the
whole UI (all four windows, entries, buttons, toggles, listbox, history pane,
scrollbar) is themed from one place. The shipped default is "Gruvbox" (dark,
medium); "Cloud Blue" is kept as the previous look. A Theme toggle in the side
Menu recolours the open windows live, history rows are colour-tagged
(COMPLETED green / FAILED red / CTR orange), and the choice is remembered in
.bank_theme. Native OS window chrome and messagebox dialogs are outside the
palette and stay platform-styled.

---------------------------------------
11.  Is a menu required, and if so, what functionality should be provided?
- Main Window Navigation: includes buttons for Update (processes transaction), Clear (resets transaction boxes), Reset (clears all input fields), and Exit (closes application).
- Side menu Theme toggle (v1.7.0): a button-style radio group (Gruvbox / Cloud Blue) that recolours the app live and remembers the choice.
- Customer Information buttons (v1.6.0): Create Account (New User mode) and, immediately to its right, Update Account (Existing User mode with a loaded account) which saves edited names + address.
- Account Creation Window Navigation: includes input fields for Name components, Initial Deposit, and Save / Create Account button.
- Side menu: includes buttons for Customer lookup and transaction history, And account creation. (This will be on the left of the main windows.)

---------------------------------------
12. Special behaviors on Start-up or Shut-down
on startup: Checks for accounts.txt and transactions.txt, if missing, creates them.
on shutdown: validates all files and safely saves changes.

---------------------------------------
13. File Requirements
Will the program read or write files?
☐ No
X Yes
If yes, describe:
v1.5.0/v1.6.0 (week 6): customer name, address, account number, and balance are
stored in the MySQL `customers` database table (see db_store.py and
docjar/notebin/wk6/mysql-setup.txt):
account_number,last_name,first_name,middle_name,address,balance (DECIMAL(12,2)).
The old accounts.txt was migrated into this table and retired. A file-backed
AccountStore remains as an offline fallback and stores the same six fields:
account_number,lastname,firstname,middlename,address,current_balance.
if user makes a transaction, it will log it in transactions.txt:
appends audit entries: account_number,amount,type,current_balance,timestamp

---------------------------------------
14. Error Handling
What errors could occur?
Error	Program Response
Non-numeric input in amount fields: Please enter numeric values only
Attempting negative/zero transaction: Amount must be greater than zero
Withdrawal exceeds current balance: Insufficient funds available
Missing account record during lookup: Account ID not found
Empty First/Last name on creation: First and Last names are required (letters only)
Non-alphabetic middle name: Middle name is optional but must be letters only
Amount too large to process ("1e999", 30+ digits): Amount is too large to process
Sub-cent amount ("0.001") rounding to $0.00: Minimum amount is $0.01
Single amount over the cap: Amount exceeds the maximum transaction limit of $10,000.00
Amount at/above the reporting threshold: transaction succeeds + "Currency Transaction Report (CTR) required" note
Address longer than the DB column (v1.5.0): "Address must be 255 characters or fewer"
Database unavailable at startup (v1.5.0): app warns and falls back to the file-backed AccountStore
Update Account with no loaded account (v1.6.0): "Load an account before updating"
Update Account with an invalid name/address (v1.6.0): same messages as account creation
Name longer than the DB column (v1.8.0): "Name must be 64 characters or fewer"
Database connection lost mid-operation (v1.8.0): one reconnect+retry, then
  "Database unavailable - please try again" (StorageError/ConnectionLostError) - no crash
Database constraint violation (v1.8.0): translated to a StorageError message
  (duplicate account number, empty required field, value too long, negative balance)

---------------------------------------
15. Testing Plan
Provide test data before coding.
Test #	Input	Expected Result
1		Create account(John,A,Doe, +$500 initial balance) records in accounts.txt with id 1000.
2		Entering "abc" in deposit field. Error message + blocking transaction.
3		Entering -$50 in Withdrawal field. Error message + blocking transaction.
4		Deposit $100 into account with the id 1000. Updated balance should reflect $100 increase.
5		Attempt Withdrawal of $1000.00 from account with id 1000(balance $600)
6		click "clear" button with values in the deposit field. Deposit field should be cleared.
6.5 Enter into the Create Account form and submit(park,h,j, +$100 initial balance). Account should be created and balance should reflect $100 increase.
7		click "reset" button. All form fields should be cleared for a supposed new user.
7.5	after a #7 test, enter in the transaction fields and submit(park,h,j,1001,$100,Deposit($2000)). the transaction should be processed Normally.

Automated pytest suite (v1.8.0) - 163 tests, all passing; the full run table
lives in ./results.md. The 66 v1.7.0 tests still pass; a new test_audit.py adds
97 security/robustness tests (SQL injection, connection drops/reconnect,
DB constraints, amount/GUI edges, decimal precision, and concurrency races),
with shared fixtures in conftest.py + bank_test_helpers.py. DB tests skip
cleanly without MySQL and GUI tests skip without a display.
Tests 1-7.5 above map to test_1 .. test_7_5. The extra
"try to break it" / edge cases the professor asked us to call out are:
    8    deposit $0.10 then $0.20 -> exactly $600.30 on file (Decimal, not float)
    9    name "J0hn" -> account creation blocked
    10   transaction on account 9999 -> "Account ID not found"
    11   $0 deposit -> "Amount must be greater than zero"
    12   search "Doe" -> account 1000 ranked first (exact last name)
    13   search "1001" / "park" -> account 1001 on top
    14   search "zzz" / blank -> empty result, no crash
    15   New/Existing User mode widget-state mapping
    16   optional (blank) middle name stored as an empty field; digits rejected
    17   "1e999" -> "Amount is too large to process", balance unchanged, logged
    18   "0.001" -> "Minimum amount is $0.01", balance unchanged, logged
    19   "$10,000.01" single deposit -> blocked by the input limit, logged
    20   exactly "$10,000.00" -> succeeds and is flagged for a CTR
    21   account creation with "$10,000.01" initial -> blocked, nothing written
    22   account creation with "$10,000.00" initial -> succeeds + CTR note
    23   injected clock -> exact frozen timestamp written to the log
    24   whitespace amount "  100  " -> accepted as $100
    25   withdrawing the exact balance -> allowed, balance $0.00
    26   case-insensitive search "dOe" -> matches
    27-34 BankFormController button logic (Update/Clear/Reset/Create/load) with
          NO tkinter and no display
    35-36 pure helpers: PDS section 4 history-line format; amount-limit validator
    37   bank_gui re-exports the moved helpers (imports headless)
    38   each test writes to pytest tmp_path, never the repo's data files
    39   the real tkinter window builds over an injected service (SKIPs headless)

Note: tests run with `pytest test_bank.py -v` (or `python3 test_bank.py`) inside
the project shell.nix, which provides pytest and tkinter.

---------------------------------------
16. AI Assistance Log
If AI is used, document how it was used.
Task	AI Used?	Description
Planning: Yes partially; State validation logic.
Debugging: Yes; Analyzed edge cases for radio button mutual exclusion and file IO.
Code Generation: Yes; Audited by me, but created by a model. This includes error handling and file logic. 
Testing: Yes; Tested edge cases and error handling.

---------------------------------------
17. Reflection
Answer after the program is completed.
What worked well?
- getting it to run was easeir than last time. finding things in nix that made it easier.
- navigation was nice. better than  the older one, and loading users is a bit better.
- tons of options added.

What problems did you encounter?
- finding things i didnt plan for (condencing the history menu as an example)
-  issues with theming. theming was a bit inconsistent in terms of some things vs my os.

What would you improve?
- QOL
- core functionality expanded apon.
- leaves open with more features yet to be added.
- diviated from the psd to make the middle name optional. (sleepy me kinda wasnt being considerate of people without a middle name.. im sorry) but at least i did fallow my plan mostly.
- visuals being more accurate, i did do it well before mainly due to me making ascii art for the ai to use as a reference i was too lazy to do it this time...
