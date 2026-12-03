# Program name: Jones-Park_CountryDataManipulation.py
# Date / version / revision: 11/22/25 1 
# Programmer(s): Park-Claude(sonnet4.5)


# What the program does:this program show the contents of the refrenced county file as 
#   a alphebeticlly sorted list in a terminal output. 
# Variable names, types, and definitions:
# Expected inputs:
# Outputs:
# Limitations:
# Dependencies:
# Included Classes and Functions:
# Results of testing:
# Other:

# ====================================================
# REVISION NOTES:
# I don't see any real output, and you really 
#   didn't include any real internal documentation.  
#   Fix these things.
# ====================================================

#!/usr/bin/env python3

# Read the counties file with error handling
try:
    with open('us-counties.2.txt', 'r') as fileHandle:
        contentOfFile = fileHandle.read()
except FileNotFoundError:
    print("Error: The file 'us-counties.2.txt' was not found.")
    print("Please ensure the file exists in the current directory.")
    exit(1)
except PermissionError:
    print("Error: Permission denied when trying to read 'us-counties.2.txt'.")
    exit(1)
except Exception as errorMessage:
    print(f"Error: An unexpected error occurred while reading the file: {errorMessage}")
    exit(1)

# Parse the file into a dictionary organized by state
countiesByState = {}

for lineOfText in contentOfFile.strip().split('\n'):
    lineOfText = lineOfText.strip()
    
    # Skip empty lines
    if not lineOfText:
        continue
    
    # Check if this is a state header (all uppercase)
    if lineOfText.isupper():
        continue
    
    # Check if line contains a comma (county, state format)
    if ', ' in lineOfText:
        countyName, stateAbbreviation = lineOfText.split(', ')
        
        # Initialize list for this state if not exists
        if stateAbbreviation not in countiesByState:
            countiesByState[stateAbbreviation] = []
        
        # Add county to the state's list
        countiesByState[stateAbbreviation].append(countyName)

# Sort states alphabetically and display results
sortedStateList = sorted(countiesByState.keys())

# Ask user if they want to view a specific state
print("=== US Counties Viewer ===\n")

# Loop until valid input is received
while True:
    userChoice = input("Would you like to view a specific state? (yes/no): ").strip().lower()
    
    if userChoice in ['yes', 'y', 'no', 'n']:
        break
    else:
        print("Invalid input. Please enter 'yes' or 'no' (or 'y'/'n').\n")

if userChoice in ['yes', 'y']:
    print("\nAvailable states:")
    print(", ".join(sortedStateList))
    
    stateToView = input("\nEnter state abbreviation (e.g., CA, TX, NY): ").strip().upper()
    
    if stateToView in countiesByState:
        # Display only the selected state
        listOfCounties = sorted(countiesByState[stateToView])
        numberOfCounties = len(listOfCounties)
        
        print(f"\n{stateToView}: {numberOfCounties} counties")
        for countyName in listOfCounties:
            print(f"{stateToView}: {countyName}")
    else:
        print(f"\nError: State '{stateToView}' not found in the database.")
        print("Please run the program again to try a different state.")
else:
    # Display all states
    for stateAbbreviation in sortedStateList:
        listOfCounties = sorted(countiesByState[stateAbbreviation])
        numberOfCounties = len(listOfCounties)
        
        print(f"{stateAbbreviation}: {numberOfCounties} counties")
        for countyName in listOfCounties:
            print(f"{stateAbbreviation}: {countyName}")
        print()