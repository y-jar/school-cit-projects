# Wasn't sure if this also counts as the assignment. but-
# ^^^this is not the homework #7, this is just after some experimentation.
# Any advice or changes?


#constants
MAX_HOURS = 999
PAY_RATE = 15

#variables
total_hours = 0
input_hours = 0
gross_pay = 0

#process gross pay and total hours in loop
while total_hours < MAX_HOURS:
    #user input
    input_hours = int(input("Please enter your hours worked: "))
    #if not <, restart w/ prompt. & process total hours and gross pay
    if total_hours + input_hours < MAX_HOURS:
        total_hours += input_hours
        gross_pay = total_hours * PAY_RATE
        print(f"Your total hours are: {total_hours}hr(s)")
        print(f"Your gross pay is: ${gross_pay}")
    else:
        print("That exceeds the max hour limit.")

print("You have exceeded the max hours!")

