# Program name: Jones-Park-A3.py
# Date / version / revision: 9/21/2025
# Programmer(s): Park Jones


# What the program does: This program takes two integer inputs
#  from the user and determines which one is greater using an If-Then-Else statement.
# Variable names, types, and definitions: userNum1&2; user entered data
# Expected inputs: two numbers from the user
# Outputs: prompts for input, and the result on what is higher or the same
# Limitations: cant enter letters?
# Dependencies: 
# Included Classes and Functions: int() input() if-statements Input()
# Results of testing: it does what is is supposed to do
# Other:

# Get the first integer from the user
userNum1 = int(input("Enter the first integer: "))

# Get the second integer from the user
userNum2 = int(input("Enter the second integer: "))

# Compare the integers using an If-Then-Else statement
if userNum1 > userNum2: # if one is bigger than two
    print(userNum1," is greater than ",userNum2)
elif userNum2 > userNum1: # if two is bigger than one
    print(userNum2," is greater than ",userNum1)
else: # if they are the same
    print("Both values are the same")