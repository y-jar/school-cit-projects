# AI GENERATED CODE
# -Park-Gemini-

import sys

# --- Admission Criteria Constants ---
# GPA threshold for high/low score pathways
GPA_HIGH_THRESHOLD = 3.0
# Minimum score required if GPA is >= 3.0
SCORE_MIN_HIGH_GPA = 60
# Minimum score required if GPA is < 3.0
SCORE_MIN_LOW_GPA = 80


def check_admission():
    """
    Prompts the user for a student's name, GPA, and test score,
    and determines acceptance based on the predefined constants.
    Input validation loops ensure valid numeric data is entered.
    """
    print("--- College Admission Status Checker ---")

    # Get student name
    user_first_name = input("Enter student's first name: ").strip().capitalize()
    user_last_name = input("Enter student's last name: ").strip().capitalize()

    # --- Get GPA input with validation loop ---
    # Loop continues until a valid float (and a reasonable GPA range) is entered.
    while True:
        try:
            gpa_input = input("Enter high school GPA (e.g., 3.2): ")
            user_gpa = float(gpa_input)
            
            
            # Simple check for a realistic GPA range
            if 0.0 <= user_gpa <= 4.0:
                 break
            else:
                print("Invalid range. GPA should typically be between 0.0 and 4.0. Please try again.")
        except ValueError:
            print("Invalid input. Please enter a numerical value for the GPA (e.g., 3.2).")

    # --- Get Test Score input with validation loop ---
    # Loop continues until a valid integer (and a reasonable score range) is entered.
    while True:
        try:
            score_input = input("Enter admission test score (e.g., 75): ")
            user_test_score = int(score_input)
            
            # Simple check for a realistic test score range
            if 0 <= user_test_score <= 100:
                break
            else:
                print("Invalid range. Test score must be a whole number between 0 and 100. Please try again.")
        except ValueError:
            print("Invalid input. Please enter a whole number for the test score (e.g., 75).")

    # --- Admission Logic Implementation ---

    # Criterion 1: High GPA pathway (Strong Academic Profile)
    # GPA of 3.0 or higher, and an admission test score of at least 60
    is_accepted_high_gpa = (user_gpa >= GPA_HIGH_THRESHOLD) and (user_test_score >= SCORE_MIN_HIGH_GPA)

    # Criterion 2: Low GPA pathway (Strong Test Performance)
    # GPA of less than 3.0, and an admission test score of at least 80
    is_accepted_low_gpa = (user_gpa < GPA_HIGH_THRESHOLD) and (user_test_score >= SCORE_MIN_LOW_GPA)

    # Acceptance is met if EITHER criterion is true
    is_accepted = is_accepted_high_gpa or is_accepted_low_gpa

    # --- Display Result ---

    full_name = f"{user_first_name} {user_last_name}"

    # Check if the student is accepted and print the corresponding message
    if is_accepted:
        print(f"\n{full_name} Congratulations you have been accepted")
    else:
        print(f"\n{full_name} Sorry, you have been rejected")

    print("--------------------------------------")


if __name__ == "__main__":
    check_admission()