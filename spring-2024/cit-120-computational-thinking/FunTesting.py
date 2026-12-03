# Park Jones
# CIT 120: Computational Thinking (4236_C0Z1)
# 3/23/2024 as of start
# This program is made to

# List of class names
class_names = ["Pickle Ball", "Water Aerobics", "Kid Yoga", "Prenatal Yoga", "Silver Sneakers"]
class_total = [0, 0, 0, 0, 0]
valid_input = [1, 2, 3, 4, 5]
user_input = 1

#print the classes and their number for the user, the user number is not the same as the array index (subscript)
def tell_user_class():
    for i in range(5):
        print('The class #',i+1, ' is ', class_names[i])

tell_user_class()

#the loop that asks for user input, assigns the variable and adds itself each time the user chooses it

while user_input in valid_input:
    user_input = int(input('Enter the class# you want to enroll in, only 1-5. When done, enter any other #'))
    if user_input in valid_input:
        class_total[user_input-1] += 1
    else:
        print('you are finished!')

#count the totals of each class, which is actually adding them all up then dividing by the class#
#for i in range(5):
#    class_total[i] = class_total[i]/(i+1)

for i in range(5):
    print('For class #',i+1,'(', class_names[i], ') the total is ', class_total[i])


    
