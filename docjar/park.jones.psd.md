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
    • make sure a user cannot process a deposit and a withdrawal simultaneously
    • adjust the customer's balance on the selected transaction
    • pull data from file for user info
________________________________________
6. Variables
List the variables you expect to use.
Variable Name	Data Type	Purpose
customerClass
    • first_name (String): Customer's first name.
    • middle_name (String): customer's middle name.
    • last_name (String): customer's last name.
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
    • First Name, Middle Name, and Last Name fields: Must not be blank/empty.
    • Name fields (First, Middle, Last): Must contain alphabetic characters only
    • Withdrawal amount: Must be numeric and strictly greater than zero.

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

IF Clear Requested:
    CLEAR deposit_amount and withdrawal_amount text boxes

IF Reset Requested:
    CLEAR all form text boxes (Names, Account Number, Transaction inputs)
```
		


________________________________________
10. User Interface Design
Draw what the user will see.
![SimpleBankOrderlyAppMockUp(1).png](SimpleBankOrderlyAppMockUp(1).png)

---------------------------------------
11.  Is a menu required, and if so, what functionality should be provided?
- Main Window Navigation: includes buttons for Update (processes transaction), Clear (resets transaction boxes), Reset (clears all input fields), and Exit (closes application).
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
If user account is created it will write it to a accounts.txt:
one record per line: account_number,lastname,firstname,middlename,current_balance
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
Empty name field on creation: First, Middle, and Last names are required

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
