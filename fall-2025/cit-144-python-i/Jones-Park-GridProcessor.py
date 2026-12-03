# Program name: Jones-Park-GridProcessor
# Date / version / revision: 10/5/15 1 1
# Programmer(s): Park-Jones


# What the program does: this program askes for the user to enter the number of rows and columns for the grids,
#   then it generates it, the first shows the random numbers, and then presents the total and average of the first grid,
#   the second only replaces a nw set of random numbers with the diffrence of the cell value and the theoretical average for
#   the numbers 0-99. 
# Variable names, types, and definitions: pickedRows pickedColumns totalOfValuesInGrid averageOfGrid counterOfRows DIFFREF_VALUE
# Expected inputs: two integers
# Outputs: the two grids, and the average and total of the first grid
# Limitations: not sure
# Dependencies: random
# Included Classes and Functions: randint()
# Results of testing: it works as intended, i had some indefinite loops on accident, but it is working well
# Other:

# import
import random

# vars&constants
pickedRows=-1 #user picked
pickedColumns=-1 #user picked
totalOfValuesInGrid=0 #the total of each value added to this
averageOfGrid=0 #the average
counterOfRows=0 #used in main loop to hold the track of rows
DIFFREF_VALUE = 49.5 # value used to find the diffrence for the second grid; cells

# -----------------------------------first grid-------------------------------------------

# prompt the user for the #of rows and columns
while True:
    
        pickedRows = int(input("Enter the number of rows for the grid: "))
        pickedColumns = int(input("Enter the number of columns for the grid: "))
        if pickedRows <= 0 or pickedColumns <= 0: #checks for correct value
            print("--Positive values only--")
        else:
            break


# main loop, generates each row
while counterOfRows < pickedRows:
    #
    counterOfColumms = 0 #before inner loop, reset the column for the row so it starts correctly

    # innerloop generates each column
    while counterOfColumms < pickedColumns:
        #
        gridCell = random.randint(0,99) #adds a value to the cell using the paramiter of nums 0 thru 99
        print(gridCell, end=' ') #ensures that it leaves room for the next cell
        totalOfValuesInGrid += gridCell
        counterOfColumms +=1
        # end of inner loop
    # once row is printed, new row is started
    print()
    counterOfRows +=1

    # end of outer loop
print()

# Calc & Print the results 
averageOfGrid = totalOfValuesInGrid / 100
print(f"Total: {totalOfValuesInGrid}")
print(f"Average: {averageOfGrid}")

# -----------------------------------Second Grid-------------------------------------------
# prep
print()
print()
counterOfRows = 0

# main loop
while counterOfRows < pickedRows:
    #
    counterOfColumms = 0

    # inner loop, new logic of Diffrence is mainly here
    while counterOfColumms < pickedColumns:
        gridCell = random.randint(0,99)
        diffrence = DIFFREF_VALUE - gridCell # get the diff, using the new generated num
        print(diffrence, end=' ')
        counterOfColumms +=1

        #end of inner loop
    #
    print()
    counterOfRows +=1

    # end of main loop