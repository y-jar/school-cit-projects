# Park Jones
# CIT 120: Computational Thinking (4236_C0Z1)
# 2/23/2024 as of start
# This program is made to Process the gross pay based on hours worked until-
# ^^^999hrs.
# note: this is the main homework submission, the other is a little off on
# ^^^the prompt.


#constants
MAX_HOURS = 999
PAY_RATE = 15

#variables
total_hours = 0
input_hours = 0
gross_pay = 0


#process gross pay and total hours in loop
while total_hours < MAX_HOURS:
    #user input "input_hours"
    input_hours = int(input("enter your hours worked: "))
    total_hours += input_hours
    #Gross pay calc
    gross_pay = total_hours * PAY_RATE
    print(f"Your total hours are: {total_hours}hr(s)")
    print(f"Your gross pay is: ${gross_pay}")
print("You have exceeded the hour limit!")

