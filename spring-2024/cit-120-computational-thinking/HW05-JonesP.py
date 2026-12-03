# Park Jones
# CIT 120: Computational Thinking (4236_C0Z1)
# 2/9/2024 as of start
# the goal of this program is to find the price of the rent
#^^^ for the type of car.
# Note: for the "Print(f"..." on line 28, i found that when i was looking at some youtube recomendations ex:
#^^^ https://youtu.be/M6rfCfbyBSY?si=KxBk3eaAz7749O2I or google: "Learn Python f-strings in JUST 8 Minutes | Python String Formatting"

#Varibles
userName = ""
carType = ""
rentDay = 0
totalCharge = 0
rentCostDay = 0
rentCost = 0
#constants
BASECHARGE = 65
#^^^fees
STANDERD_FEE == 10
SUV_FEE = 15
VAN_FEE = 25

#1st prompt/ get user input "userName"
userName = str(input("	hello, please enter your name: "))

#2nd prompt/ give options & prices to find type of car with price.
print(" ")
print(f"	To start with your process {userName}, please enter your car type!")
print("The 4 options are: compact, standerd, SUV, van.")
print("The base charge for ANY rental car is $65.00.")
print("-Additional- fees per day are for the following: Compact; $0, Standard; $10, SUV; $15, Van; $25.")

#3rd prompt/ user imput "carType" "rentDay"
carType = input("Enter car type here: ")
print(" ")
rentDay = int(input("	Now enter the amount of days you wish to rent here: "))

#-Process pricings-
#/"carType" ifs adding fees
if carType == "standerd":
    rentCostDay += STANDERD_FEE
if carType == "Standerd":
    rentCostDay += STANDERD_FEE
#
if carType == "SUV":
    rentCostDay += SUV_FEE
if carType == "suv":
    rentCostDay += SUV_FEE
if carType == "Suv":
    rentCostDay += SUV_FEE
#
if carType == "van":
    rentCostDay += VAN_FEE
if carType == "Van":
    rentCostDay += VAN_FEE
#/calc for final output
rentCost = rentCostDay * rentDay
totalCharge = rentCost + BASECHARGE

#-final output-
print(f"{userName}, your total charge for rent is:")
print("---------------------")
print(f"Rent cost ({carType}): ${rentCost}")
print(f"Base charge: ${BASECHARGE}")
print("---------------------")
print(f"Your Total: ${totalCharge}")

#testpast print(f"{carType} {rentDay} {rentCostDay}")

