# Program name: Jones-Park-CubeVolume.py
# Date / version / revision: 10/25/2025 1 1
# Programmer(s): Park Jones

# What the program does: this program accepts input
#  three times for Width Length and Height to calculate the volume of the cube using a seprate function.
# Variable names, types, and definitions:
# Expected inputs: 3 numbers that are positive
# Outputs: a set of strings for prompts and corrections, and results at the end
# Limitations:
# Dependencies: none
# Included Classes and Functions: GetPositiveValue FindCubeVolumeAndDisplay
# Results of testing: it works as intended
# Other:


# get user input function
def GetPositiveValue(prompt):
    while True:
        try:
            userinput = float(input(prompt))#user input
            if userinput > 0:
                return userinput #returns if positive
            else:
                print("Please enter a positive value (0.? - 999999)")
        except (ValueError, TypeError): print("Try Again :) ")
    #

# calc user value into final result
def FindCubeVolumeAndDisplay():
    
    cubeHeight=GetPositiveValue("Enter a Height Value: ")# get height
    cubeWidth=GetPositiveValue("Enter a Width Value: ")# get width
    cubeLength=GetPositiveValue("Enter a Length Value: ")# get Length

    #get volume
    cubeVolume=cubeLength*cubeWidth*cubeHeight # L*W*H

    # print the results
    print("\n--Results--")
    print("the users enter values of LWH are:" \
    f"\n{cubeLength}, {cubeWidth}, {cubeHeight}" \
    f"\nThe Volume is:" \
    f"\n{cubeVolume}")

#Run
FindCubeVolumeAndDisplay()