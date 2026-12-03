# Program name: Jones-Park-A2.py
# Date / version / revision: 9/14/25 1 0
# Programmer(s): Park J


# What the program does: this program asks for a name, then for 2 numbers, after is adds
#   them and displays the result.
# Variable names, types, and definitions:
# Expected inputs: after prompts the user is to enter a name, and two values for the
    # result
# Outputs: the users name, and values with also the result of addition.
# Limitations: doesnt take into consideration of the user entering a letter for a value
#    input.
# Dependencies:user input
# Included Classes and Functions:int() input() print()
# Results of testing:it functions as described
# Other:N/A

# get user name
userName = input("Enter your name here: ")

# ask for a Num#
userNum1=input("Thanks! Now enter a value(number): ")
userNum2=input("And another number please: ")

# convert values to integers
num1AsInt=int(userNum1)
num2AsInt=int(userNum2)

# calc result
resultOfAddition=num1AsInt+num2AsInt

# display result
print(f"{userName}, the result is: {num1AsInt} + {num2AsInt} = {resultOfAddition}")

# print(userName,userNum1,userNum2)