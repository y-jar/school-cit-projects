# Program name: square root demo
# Date / version / revision: 9-7-25, 1, 0
# Programmer(s): Park Jones

# What the program does: asks for an input as an integer 
#   and then square roots it then prints one as raw data and 
#   the other as a formated roudned up with 2 decinmal places
# Variable names, types, and definitions: 
# - intFromUser, integer, user inputed data for convertion
# - squareRootedFloat, float, the final result as raw data
# Expected inputs: a numerical value such as 1 2 3 4 5 23 50
# Outputs: any number that would be the square rooted value 
#   of the input with raw output and formated
# Limitations: has no input validation so the user can just enter any letter
# Dependencies: math
# Included Classes and Functions: sqrt from math
# Results of testing: does preform the action of square rooting from integer values
# Other: this was made for school

# get modules
import math #uses math methods/objects

# prompt user for an integer
intFromUser = int(input("Enter an integer: "))

# calc SqrRoot from user as a float value
squareRootedFloat = math.sqrt(intFromUser) #uses math

# print output
print(" Square root (float): ", squareRootedFloat) #raw output
print("\n\n","Square root (rounded to 2 decimal places): " \
"{:.2f}".format(squareRootedFloat)) # formated