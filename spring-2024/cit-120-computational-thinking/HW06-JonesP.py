# Park Jones
# CIT 120: Computational Thinking (4236_C0Z1)
# 2/18/2024 as of start
# the goal of this program is to gather the price for a dog play-care total price depending on the weight of the dog.

#varibles

#constants: L=less than, T=Inculsive Through, G= Greater than.
WEIGHT_L15 = 55
WEIGHT_15T30 = 75
WEIGHT_31T80 = 105
WEIGHT_G80 = 125
#TBD
onr_name = ""
dog_name = ""
dog_breed = ""
dog_age = 0
dog_weight = 0
total_cost = 0
weekly_fee = 0

#get user imput "onr_name" "dog_name" "breed" "age" 
print("Thank you for choosing Dog Daze! We ask you to please enter your name, your dog's name, breed, age, and weight.")
onr_name = str(input("Please enter your name: "))
dog_name = str(input("Your dog's name: "))
dog_breed = str(input("Your dog's breed: "))
dog_age = input("Your dog's age(specify years or months: ")

#Process weight "dog_weight", "constants", "weekly_fee"
dog_weight = float(input("your dogs weight with only a number with or without a decimal(Lbs): "))
if dog_weight < 15:
    weekly_fee = WEIGHT_L15
elif 15 <= dog_weight <= 30:
    weekly_fee = WEIGHT_15T30
elif 31 <= dog_weight <= 80:
    weekly_fee = WEIGHT_31T80
elif dog_weight > 80:
    weekly_fee = WEIGHT_G80
else:
    print("You have not entered a valid weight value")
    dog_weight = float(input(" Please enter a valid weight with only a number(Lbs): "))

#Output cost & other data in the Bill
total_cost = weekly_fee
print(f"hello {onr_name} here is your weekly bill:")
print("------------")
print(f"Owner: {onr_name}")
print(f"Dog: {dog_name}(breed: {dog_breed})")
print(f"Age: {dog_age}")
print(f"Weight: {dog_weight}Lb")
print("------------")
print(f"Total cost: ${total_cost}")
