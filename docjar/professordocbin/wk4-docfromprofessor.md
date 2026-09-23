Use your favorite drawing program (we downloaded draw.io, but use another if you prefer) to mock up a GUI for banking. Obviously, make it much more functional and pleasing to look at than mine.


Note, I have a main window for most functions, but a separate Account Creation window, since account creation doesn't happen as often as routine transactions.  The GUIs (either the "main" or the "account creation", you need to think this through) should initially allow the user to input the account name, number, and initial balance into text boxes. Use separate inputs for first name, middle name, and last name. You will also need boxes for Deposits and Withdrawals. You will need at least buttons for Create, Update, Clear, and Reset functions (and maybe for functions we haven’t thought of yet - don't worry about that for now).



Fill out the Program Specification Document, incorporating the information both from the GUI and the requirements below:



More requirements:  Check that the full name of the customer is entered and that only numeric values are entered in the number fields. Separate the business logic by creating a Customer class that includes Deposit and Withdrawal methods and an Update button. Only positive values for both Deposit and Withdrawals are to be allowed (the program will of course subtract the amount of a Withdrawal). It should be impossible to do a Withdrawal and a Deposit at the same time. After each transaction, any amounts entered for Deposit or Withdrawal, etc. must be cleared before the next transaction (with a Reset button).



The functions of the buttons are (and more buttons might be needed as we think more about this):

Create – Opens a new window, creates a new account and saves to a file (see below), buttons will be needed in this new window, like Create and Close Window,

Update – takes the amounts from the Deposit and Withdrawal boxes and updates the amount in the account,

Clear – clears the amounts in the Deposit and Withdrawal boxes,

Reset – Clears all the boxes for a new customer,

Exit – closes the app.


I would use Radio buttons for account type (although we only have checking right now) and for Deposit / Withdrawal.



We need to keep up with certain information, and we will use files for now. Databases will come next week.



We need a file to record the account information - names, initial deposit, account ID, current balance, etc. Hint: You want to structure the file with one "record" per line, something like this: account number, lastname, firstname, middlename, current balance. You do not want this: Name = John Doe. The reasons are: You don't have to have "Name = " for every record, since that will show up in the same place in each line, and you want "Name" split into components, firstname, lastname, etc. This makes it easier to search for particular values. For example, if you were doing addresses, splitting the address into fields like Street number, Street, etc. is much better than 123 Elm Street. You might want to sort out all the Elm Street addresses, for example.



We need a "transaction log" file to hold details of every transaction: Account number, amount, deposit or withdrawal, current balance, etc.



Processing flow:



New account: New account generation would write information to the account info file. We need to look at the last number in that file to determine the next available account number. Start with 1000. Write all account information to account file, in proper order. Since there will be an initial deposit, this amount needs to be saved as well.



Transaction: Based on account number, read current balance from the account info file, process the transaction, record the transaction to the transaction file, update the current balance in the account info file.





Test your bank. Try to break it. Put every test you perform and

the results of that test in a document and upload it as well. I think a table

(think Excel or a spreadsheet) works best to record your testing.


What to turn in (and remember, in general I don't like zip files);


    Your GUI mockup, saved as a draw.io file.
    Your Program Development Document.
    The node in CherryTree where you worked through this assignment, including all prompts, all outputs from the AI, screen snippets of the running code (or the error message(s)) if it doesn't, snippets of the app being tested and functioning (the more of these the better).
    A spreadsheet showing what you tested and the results.


If something is unclear (especially if you think of something i missed), email me for clarification.  Emphasis on thinking.  Emphasis on seeking clarification when something is unclear.  Both essential job skills.
