# Program name: Jones-ParkFile1Assingment.py
# Date / version / revision: 11/10/25 2 2
# Programmer(s): park jones


# What the program does: Reads a file line by line to 
    # write down the results to a seprate file, results like 
    # max value min value and average as well as ranges of value groups
# Variable names, types, and definitions:
# Expected inputs: file that contains a large asortment of numbers at 5 intengers long
# Outputs: something like this if used the provided file and if they are numbers it would 
#   use the values. if not it will close and show an error for the user.
# -------------------------------
# ---Results from input_file---

# Total valid numbers: number
# Minimum value: number
# Maximum value: number
# Average value: number

# Number ranges and counts:
# 00000 - 09999: number
# 10000 - 19999: number
# 20000 - 29999: number
# 30000 - 39999: number
# 40000 - 49999: number
# 50000 - 59999: number
# 60000 - 69999: number
# 70000 - 79999: number
# 80000 - 89999: number
# 90000 - 99999: number
# -------------------------------

# Limitations: same as results of testing which would be that it would only work with 5 digit values and it ignores non numeric values like 'one'
# Dependencies: none
# Included Classes and Functions: analyze_file and store_results
# Results of testing: it works, but it doesnt provide store_results any 
    # cli inputs or outputs so the user doesnt get any realtime view. it just stores the correct results into a file and closes if no errors are present
# Other:

def analyze_file(file_path):
    # Variables to track statistics
    min_value = float('inf')#updates when lower is compared
    max_value = float('-inf')#updates when higher is compared
    sum_of_values = 0 # at the end of the program, it will be used to get the average
    count = 0 # used in a check and the calucation of the average
    range_counts = [0] * 10 # For the range values to count 00000-99999


    # Main File Handler
    try:
        with open(file_path, "r") as file:
            for line in file:#each iteration will check if value, if higher or lower than the min and max, and then it will add it to the index
                try:
                    # Convert line to integer(and cleans it)
                    value = int(line.strip())

                    # Update min, max, sum, and count if they are within newer ranges
                    if value < min_value: #if the value is lower than the current lowest then set the new lowest
                        min_value = value
                    if value > max_value: #same as the one above but for max value
                        max_value = value
                    sum_of_values += value # the sum being updated
                    count += 1 # the count being updated

                    # sort values into the ranges
                    range_index = value // 10000 #getting the range index
                    range_counts[range_index] += 1 # Adds to the list
                except ValueError:
                    # If a line can't be converted to an integer, skip it
                    continue
    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found.")
    if count == 0:
            print("No valid integers found in the file.")
            return

    # Calc average
    average = sum_of_values / count

    # Display Results
    output_file = "Jones.Park.input.file.analysis.txt"
    # store the results using the gathered data
    store_results(average, output_file, min_value, max_value, count, range_counts)

    # into the output file

def store_results(average, output_file, min_value, max_value, count, range_counts):
    # file handler
    try:
        with open(output_file,"w") as file:
            # write results into it?
            # 
            # print the stats
            file.write("---Results from input_file---\n\n")
            file.write(f"Total valid numbers: {count}\n")
            file.write(f"Minimum value: {min_value}\n")
            file.write(f"Maximum value: {max_value}\n")
            file.write(f"Average value: {average:.2f}\n\n")

            # ranges stats
            file.write("Number ranges and counts:\n")
            #
            # >:( This was mind melting
            # 
            # NOTE: i really dont know any other way to make this more understandable, i mean i can 
            #   understand it with the comments, so if this was what you were refering to by not 
            #   enough documentation i dont know how to fix it. my vocab has evaded me to not help in this.
            #
            for i, countInRange in enumerate(range_counts): # two vars, one for ranges, the other 
                                                            # for the count of the values in range
                lowEnd = i * 10000 # the first ##### in '00000 - 09999' and so on...
                highEnd = lowEnd + 9999 # sets the second ##### in '00000 - 09999' and so on...
                file.write(f"{lowEnd:05d} - {highEnd:05d}: {countInRange}\n") #writes it to file and formated
    except FileNotFoundError:
        print(f"Error: The file '{output_file}' was not found.")


file_path = "large.file.of.numbers.txt"#
analyze_file(file_path)