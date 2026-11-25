tl:dr  You are given some legacy spreadsheets with computer, printer, and server information.  You are to combine these and save to a file that can be easily passed on to your boss, along with the app you develop to read, write, delete, etc. the data.  Do not use a database.  And then, develop another app to do some testing on the performance of various searches and sorting algorithms using the data file.  


Unified IT Asset Inventory System

Background Scenario

Organizations often maintain technology inventories in multiple formats. A college may have separate inventory files for computers, printers, servers, network devices, and other equipment. These files are frequently created by different departments and may contain different fields and formats.

Your task is to design and develop a system that consolidates asset information into a single inventory that can be maintained and analyzed, while being transportable between various devices (so, no database to be used).

Record all interactions with AI, both prompts and outputs. Include screenshots / screen snippets where possible. Note the AI(s) and model(s) used.


  


Part 1: Data Analysis and Schema Design

You will be provided with multiple CSV files containing IT asset information. Example files below.

Requirements

    Examine the contents of all provided CSV files.
    Identify fields that are common across multiple files.
    Design a unified schema that can represent all asset types.
    Document and verify your schema design.

Include in your documentation (and you will need this later): Your final schema.


  


Part 2: Data Conversion Utility

Develop a Python application that converts asset information from CSV files into a persistent inventory format.

Requirements

The application should allow a user to:

    Load one or more CSV files of IT assets (computers, printers, servers).
    Store asset information in an appropriate in-memory data structure.
    Validate imported using test files.
    Save inventory data to a file format suitable for later use (most likely .json).
    Reload previously saved inventory data.

Deliverables

    Source code of app.
    Documentation describing the data structure(s) used.
    A short explanation of why those structures were selected.

  


Part 3: Inventory Management Application

Develop a Python GUI app for maintaining the inventory. This is separate app from the Data Conversion Utility above.

Requirements

The application should support standard inventory operations, including:

    Loading files containing and viewing asset information
    Adding records
    Editing records
    Deleting records
    Searching for records of any type
    Displaying inventory statistics
    Saving inventory as a dictionary (a data structure) in a file (probably a .json file)

The design of the user interface is your choice.

Deliverables

    Source code
    User documentation
    Validation based on known data (the file produced by the Data Conversion app, based on the test files below)

  


Part 4: Data Structure and Algorithm Analysis

Create a separate Python application that evaluates the efficiency of various methods of inventory operations.

Requirements

Using your saved inventory data:

    Load the inventory file.
    Implement and compare multiple searching methods (Python has a timing function).
    Implement and compare multiple sorting methods.
    Measure and report execution times.
    Analyze how performance changes as the number of records increases.

Deliverables

    Source code
    Performance results
    Analysis of findings, particularly search and sort times for various sorting algorithms


Test files: Use only for testing during development.  For production testing, have your AI generate similar files with at least 500 entries per file (and files with at least 5000 entries for sorting / searching tests).  Hopefully this is a large enough number to get meaningful times when testing the sorting algorithms.
