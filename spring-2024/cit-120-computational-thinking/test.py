def main():
    # List of class names
    class_names = ["Pickle Ball", "Water Aerobics", "Kid Yoga", "Prenatal Yoga", "Silver Sneakers"]
    
    # Initialize a list to store the counts for each class
    class_counts = [0] * len(class_names)
    
    # Prompt the user to enter the number representing a class
    while True:
        class_number = input("Enter the class number (1-5) or 'done' to finish: ")
        if class_number == 'done':
            break
        elif class_number.isdigit() and 1 <= int(class_number) <= len(class_names):
            class_counts[int(class_number) - 1] += 1
        else:
            print("Invalid input. Please enter a number from 1 to 5 or 'done'.")
    
    # Display the class number, name, and number of requests for each class
    print("Class Number\tClass Name\tRequests")
    for i, class_name in enumerate(class_names):
        print(f"{i + 1}\t\t{class_name}\t{class_counts[i]}")

if __name__ == "__main__":
    main()