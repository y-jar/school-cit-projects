# Program name: List1-A-F.py
# Date / version / revision: 11/15/25 23? 2
# Programmer(s): Parkと
# -Gemini
# -Claude(sonnet 4.5)


# What the program does: 
# -takes user to a menu that
# --provides options to add edit change names.
# --the option to search for a name
# --sort the list in memory and display it in the cli
# --the option to clear the list in memory
# --save the list(on memory) to file
# --a debug menu option that shows options that:
# ---view raw contents of the list file
# ---save collected logs in the sessionLogs list to the assosiated logs file

# Limitations: 
# -really just accepts any string as input, you could just say a 'a Kool Dude' 
#   it being fine. which makes sense due to names being complex at times. i know 
#   that might bite me in the butt, but ill accept my fate.
# -if the program crashes it would not save any prevous data from that session due to
#   it being not autosaving. Which is intentinonal, mainly due to the same reason the logs
#   not autosaving to file, privacy.

# Dependencies: sys
# Included Classes and Functions: functions "custom_print,addName,deleteName,editName,
# --clearList,searchName,sortList,displayList,saveToFile,exitProgramAndSave,
# --loadDataOnInit,viewFileContents,saveSessionLogs,debugMenu,mainMenu"

# Results of testing: 
# -all functions well acording to List1-A-Tests.odt as of nov 15th
# --Update on testing Nov 25th: Refer to the test doc for the updated version

# revision goals Nov25th: 
# -improve internal documentation DONE
# -add more functinality; summery:
# --update/edit name function DONE
# --clear name list DONE
# --searcj name function update: allow to display the name, and position in list 
#   like: ({name} is the 100th letter)
# --for debug: allow the user to select a new menu option that will open a debug 
#   menu(will currently just have a view file contents)


import sys

# ==============================================================================
# ==== 📂 Global Variables & Constants ====
# ==============================================================================

# Global list to hold the names
nameList = []

# File name for data persistence (made all caps as requested)
FILE_NAME_DATA = "nameList_data.txt"

# File name for session logs
FILE_NAME_LOGS = "List_Logs.txt"

# Container to store all output from the session
sessionLogs = []


# ==============================================================================
# ==== 🖨️ Custom Print Function ====
# ==============================================================================

def custom_print(*args, sep=' ', end='\n', file=None, flush=False):
    """
    Custom print function that works identically to built-in print()
    but also stores all output in sessionLogs for later retrieval.
    
    Parameters:
    - *args: Variable number of arguments to print (same as print())
    - sep: String separator between arguments (default: ' ')
    - end: String appended after the last argument (default: '\n')
    - file: File object (not used, kept for compatibility)
    - flush: Whether to flush the output (passed to print())
    
    Process:
    - Converts all arguments to strings and joins them with separator
    - Appends the end character
    - Stores the complete output string in sessionLogs list
    - Calls the built-in print() to display the output normally
    """
    # Convert all arguments to strings and join with separator
    output = sep.join(str(arg) for arg in args) + end
    
    # Store the output in sessionLogs (strip the trailing newline for storage)
    sessionLogs.append(output.rstrip('\n'))
    
    # Call the built-in print function to display output normally
    print(*args, sep=sep, end=end, flush=flush)


# ==============================================================================
# ==== 🛠️ Core Functionality (Options) ====
# ==============================================================================

def addName():
    """
    Allows the user to add one or more names to the nameList
    in a loop until they choose to stop.
    
    Process:
    - Prompts user for name input in a continuous loop
    - Validates that input is not empty
    - Checks for duplicate names and warns user
    - Adds valid names to the global nameList
    - Exits loop when user types 'done'
    """
    custom_print("\n--- ➕ Add Name(s) ---")
    
    while True:
        newName = input("Enter the name to add (or type 'done' to return to menu): ").strip()
        
        if newName.lower() == 'done':
            custom_print("Returning to main menu.")
            break
            
        if newName:
            # Check if the name is already in the list (optional, but good practice)
            if newName in nameList:
                custom_print(f"Warning: '{newName}' is already in the list.")
            else:
                nameList.append(newName)
                custom_print(f"'{newName}' has been added.")
        else:
            custom_print("Name cannot be empty. Please try again or type 'done'.")


def deleteName():
    """
    Deletes a specified name from the nameList.
    
    Process:
    - Prompts user for the exact name to delete
    - Attempts to remove the name from the list
    - Reports success or failure (if name not found)
    """
    custom_print("\n--- 🗑️ Delete Name ---")
    
    nameToDelete = input("Enter the name to delete: ").strip()
    
    try:
        nameList.remove(nameToDelete)
        custom_print(f"Success: '{nameToDelete}' has been deleted from the list.")
    except ValueError:
        custom_print(f"Error: '{nameToDelete}' was not found in the list.")


def editName():
    """
    Allows the user to update/edit an existing name in the nameList.
    
    Process:
    - Prompts user for the name they want to change
    - If found, prompts for the new name
    - Replaces the old name with the new name
    - Reports success or failure
    """
    custom_print("\n--- ✏️ Edit Name ---")
    
    if not nameList:
        custom_print("The list is currently empty. Nothing to edit.")
        return
    
    oldName = input("Enter the name you want to edit: ").strip()
    
    if oldName in nameList:
        newName = input(f"Enter the new name to replace '{oldName}': ").strip()
        
        if newName:
            # Find the index and replace
            index = nameList.index(oldName)
            nameList[index] = newName
            custom_print(f"✅ Success: '{oldName}' has been changed to '{newName}'.")
        else:
            custom_print("Error: New name cannot be empty. Edit cancelled.")
    else:
        custom_print(f"❌ Error: '{oldName}' was not found in the list.")


def clearList():
    """
    Clears all names from the nameList after user confirmation.
    
    Process:
    - Displays current number of names
    - Asks for confirmation (y/n)
    - Clears the list if confirmed
    - Cancels operation if not confirmed
    """
    custom_print("\n--- 🧹 Clear Name List ---")
    
    if not nameList:
        custom_print("The list is already empty.")
        return
    
    custom_print(f"⚠️ Warning: This will delete all {len(nameList)} names from the list.")
    confirmation = input("Are you sure you want to clear the entire list? (y/n): ").strip().lower()
    
    if confirmation == 'y' or confirmation == 'yes':
        nameList.clear()
        custom_print("✅ The list has been cleared. All names have been removed.")
    else:
        custom_print("Operation cancelled. The list remains unchanged.")


def searchName():
    """
    Searches for a name in the nameList and reports if it is found.
    Enhanced to also display the position of the name in the list.
    
    Process:
    - Prompts user for search query
    - Searches for exact match in nameList
    - If found, displays the name and its position (1-based index)
    - If not found, reports that the name is not in the list
    """
    custom_print("\n--- 🔍 Search Name ---")
    
    searchQuery = input("Enter the name to search for: ").strip()
    
    if searchQuery in nameList:
        # Find the position (1-based index)
        position = nameList.index(searchQuery) + 1
        
        # Determine ordinal suffix (1st, 2nd, 3rd, 4th, etc.)
        if 10 <= position % 100 <= 20:
            suffix = 'th'
        else:
            suffix = {1: 'st', 2: 'nd', 3: 'rd'}.get(position % 10, 'th')
        
        custom_print(f"✅ Found: '{searchQuery}' is the {position}{suffix} name in the list.")
    else:
        custom_print(f"❌ Not Found: '{searchQuery}' is NOT in the list.")


def sortList():
    """
    Sorts the nameList alphabetically in place.
    Uses Python's built-in sort() method with case-insensitive key.
    When names differ only by case, lowercase comes before uppercase.
    """
    if nameList:
        # Sort case-insensitively, but maintain stable sort for same-case names
        # Using key=str.lower makes 'bob' and 'Bob' sort together alphabetically
        nameList.sort(key=str.lower)
        custom_print("The list has been **sorted** alphabetically.")
    else:
        custom_print("The list is currently empty. Nothing to sort.")


def displayList():
    """
    Displays the current contents of the nameList with numbered indices.
    Shows message if list is empty.
    """
    if nameList:
        custom_print("\n--- 📋 Current List of Names ---")
        # Use enumerate to display names with 1-based index
        for index, name in enumerate(nameList, 1):
            custom_print(f"    {index}. {name}")
        custom_print("-" * 30)
    else:
        custom_print("\n--- 📋 Current List of Names ---")
        custom_print("    The list is currently **empty**.")
        custom_print("-" * 30)


# ==============================================================================
# ==== 💾 File Handling & Exit ====
# ==============================================================================

def saveToFile():
    """
    Saves the current nameList to the data file without exiting the program.
    Allows users to persist data at any time during operation.
    
    Process:
    - Opens the data file in write mode (overwrites existing content)
    - Writes each name on a new line
    - Reports success with count of names saved
    - Handles IOError if file write fails
    - Returns to main menu after save
    """
    custom_print("\n--- 💾 Save to File ---")
    
    try:
        with open(FILE_NAME_DATA, 'w') as fileHandler:
            # Write each name on a new line
            fileHandler.write('\n'.join(nameList))
        custom_print(f"✅ Success: Saved **{len(nameList)}** names to **{FILE_NAME_DATA}**.")
    except IOError:
        custom_print(f"❌ Error: Could not write the list to the file {FILE_NAME_DATA}.")


def loadDataOnInit():
    """
    Attempts to load data from the file on program startup.
    
    Process:
    - Opens the data file in read mode
    - Reads all lines and strips whitespace
    - Filters out empty lines
    - Populates the global nameList
    - Reports number of names loaded
    - Handles FileNotFoundError if file doesn't exist
    - Handles other exceptions gracefully
    """
    try:
        with open(FILE_NAME_DATA, 'r') as fileHandler:
            global nameList
            # Read names, strip whitespace, and filter out empty lines
            nameList = [line.strip() for line in fileHandler.readlines() if line.strip()]
        custom_print(f"\n[Startup] Loaded **{len(nameList)}** names from {FILE_NAME_DATA}.")
    except FileNotFoundError:
        custom_print(f"\n[Startup] No existing data file ({FILE_NAME_DATA}) found. Starting with an empty list.")
    except Exception as e:
        custom_print(f"\n[Startup] An unexpected error occurred during file loading: {e}")


def exitProgramAndSave():
    """
    Writes the current nameList to a file and exits the program.
    
    Process:
    - Opens the data file in write mode (overwrites existing content)
    - Writes each name on a new line
    - Reports success with count of names saved
    - Handles IOError if file write fails
    - Calls sys.exit() to terminate the program
    """
    custom_print("\n--- 🛑 Exiting Program ---")
    
    try:
        with open(FILE_NAME_DATA, 'w') as fileHandler:
            # Write each name on a new line
            fileHandler.write('\n'.join(nameList))
        custom_print(f"✅ Success: Wrote the current list of **{len(nameList)}** names to **{FILE_NAME_DATA}**.")
    except IOError:
        custom_print(f"❌ Error: Could not write the list to the file {FILE_NAME_DATA}.")
        
    custom_print("Goodbye!")
    sys.exit() # Use sys.exit() to stop the program immediately


# ==============================================================================
# ==== 🔧 Debug Menu ====
# ==============================================================================

def viewFileContents():
    """
    Debug function to view the raw contents of the data file.
    Useful for troubleshooting file format issues.
    
    Process:
    - Attempts to open and read the entire data file
    - Displays the raw file contents
    - Handles FileNotFoundError if file doesn't exist
    - Handles other exceptions gracefully
    """
    custom_print("\n--- 📄 View File Contents (Debug) ---")
    
    try:
        with open(FILE_NAME_DATA, 'r') as fileHandler:
            contents = fileHandler.read()
            if contents:
                custom_print("\n--- File Contents ---")
                custom_print(contents)
                custom_print("--- End of File ---")
            else:
                custom_print("The file exists but is empty.")
    except FileNotFoundError:
        custom_print(f"❌ Error: The file '{FILE_NAME_DATA}' does not exist yet.")
    except Exception as e:
        custom_print(f"❌ Error reading file: {e}")


def saveSessionLogs():
    """
    Saves all recorded output from the current session to a log file.
    Allows users to preserve session history for testing or documentation.
    
    Process:
    - Opens the log file in write mode (overwrites existing log file)
    - Writes all entries from sessionLogs list, one per line
    - Reports success with count of log entries saved
    - Handles IOError if file write fails
    - Does not clear sessionLogs after saving (preserves in-memory logs)
    """
    custom_print("\n--- 💾 Save Session Logs ---")
    
    if not sessionLogs:
        custom_print("No session logs to save. The session log is empty.")
        return
    
    try:
        with open(FILE_NAME_LOGS, 'w') as fileHandler:
            # Write each log entry on a new line
            fileHandler.write('\n'.join(sessionLogs))
        custom_print(f"✅ Success: Saved **{len(sessionLogs)}** log entries to **{FILE_NAME_LOGS}**.")
    except IOError:
        custom_print(f"❌ Error: Could not write session logs to the file {FILE_NAME_LOGS}.")


def debugMenu():
    """
    Debug menu for developers/testers to access special functions.
    Currently includes file content viewer and session log saver.
    
    Process:
    - Displays debug menu options
    - Handles user input for debug operations
    - Returns to main menu when user is done
    """
    custom_print("\n--- 🐛 Debug Menu ---")
    
    while True:
        custom_print("\n==============================================")
        custom_print("           🔧 Debug Options 🔧           ")
        custom_print("==============================================")
        custom_print(" 1. View File Contents")
        custom_print(" 2. Save Session Logs")
        custom_print(" 3. Return to Main Menu")
        custom_print("----------------------------------------------")
        
        choice = input("Enter your choice (1-3): ").strip()
        
        if choice == '1':
            viewFileContents()
        elif choice == '2':
            saveSessionLogs()
        elif choice == '3':
            custom_print("Returning to main menu.")
            break
        else:
            custom_print("\n🚨 Invalid choice. Please enter a number from 1 to 3.")


# ==============================================================================
# ==== ⚙️ Main Application Loop ====
# ==============================================================================

def mainMenu():
    """
    Displays the main application menu and handles user input.
    This is the primary user interface loop for the program.
    
    Process:
    - Loads data from file on startup
    - Displays menu options in a continuous loop
    - Routes user input to appropriate functions
    - Validates user input and provides error messages
    - Continues until user chooses to exit
    """
    
    loadDataOnInit() # Load data when the menu starts

    while True:
        custom_print("\n==============================================")
        custom_print("           📚 Application Menu 📚           ")
        custom_print("==============================================")
        custom_print(" 1. Add Name(s)")
        custom_print(" 2. Delete Name")
        custom_print(" 3. Edit Name")
        custom_print(" 4. Search for Name")
        custom_print(" 5. Sort and Display List")
        custom_print(" 6. Clear Entire List")
        custom_print(" 7. Save to File")
        custom_print(" 8. Debug Menu")
        custom_print(" 9. **Exit Program** (Saves List to File)")
        custom_print("----------------------------------------------")
        
        choice = input("Enter your choice (1-9): ").strip()
        
        if choice == '1':
            addName()
        elif choice == '2':
            deleteName()
        elif choice == '3':
            editName()
        elif choice == '4':
            searchName()
        elif choice == '5':
            sortList()
            displayList() 
        elif choice == '6':
            clearList()
        elif choice == '7':
            saveToFile()
        elif choice == '8':
            debugMenu()
        elif choice == '9':
            exitProgramAndSave()
        else:
            custom_print("\n🚨 Invalid choice. Please enter a number from 1 to 9.")


# ==============================================================================
# ==== 🚀 Program Entry Point ====
# ==============================================================================

if __name__ == "__main__":
    mainMenu()