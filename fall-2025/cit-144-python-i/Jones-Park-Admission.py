# Program name: Jones-Park-Admission.py
# Date / version / revision: 9/28/25 2 2
# Programmer(s): park j


# What the program does: What the program does: Determines student acceptance 
#   based on GPA and test scores.
# Variable names, types, and definitions: userFN, userLN,studentGPA,studentAdmissionTS,ACCEPTEDS,REJECTEDS
# Expected inputs: numbers and names(numbers or letters)
# Outputs: ACCEPTEDS REJECTEDS & prompts to enter data
# Limitations: i left out a max gpa or test score
# Dependencies: none aside from a keyboard
# Included Classes and Functions: while, try, print, input, float,
# Results of testing: expected results, known issue is a uncapped GPA score
# Other: none

# basic vars and constants
userFN=input("Enter your first name: ")
userLN=input("Enter your last name: ")
studentGPA=None
studentAdmissionTS=None
ACCEPTEDS=f"{userFN} {userLN}, Great!, you got accepted!"
REJECTEDS=f"{userFN} {userLN}, Better luck next time! :)"

# gather GPA & admission test score with the while loop
# breaks loop if successful
while True:
    studentGPA=float(input("Enter your GPA: "))
    studentAdmissionTS=float(input("Enter the test score: "))
    if studentAdmissionTS > 100: #checks for the max score a test can have
        print("enter a valid score")
    else:
        break

# check if student is meets

# Requirement 1: GPA >= 3.0 AND Score >= 60
criteria1 = (studentGPA >= 3.0 and studentAdmissionTS >= 60)
# Requirement 2: GPA < 3.0 AND Score >= 80
criteria2 = (studentGPA < 3.0 and studentAdmissionTS >= 80)

# Check if the student meets EITHER criteria1 OR criteria2 with a if statment
if criteria1 or criteria2:
    print(ACCEPTEDS)
else:
    print(REJECTEDS)