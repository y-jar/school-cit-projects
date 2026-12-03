# This program demonstrates several string testing methods.

def main():
    # Get a string from the user.
    user_string = input('Enter a string: ')

    print('This is what I found about that string:')

    # Test the string.
    # isalnum(): Checks if all characters are alphanumeric (letters or numbers).
    if user_string.isalnum():
        print('The string is alphanumeric.')

    # isdigit(): Checks if all characters are digits (0-9).
    if user_string.isdigit():
        print('The string contains only digits.')

    # isalpha(): Checks if all characters are letters.
    if user_string.isalpha():
        print('The string contains only alphabetic characters.')

    # isspace(): Checks if all characters are whitespace (spaces, tabs, newlines).
    if user_string.isspace():
        print('The string contains only whitespace characters.')

    # islower(): Checks if all cased characters are lowercase.
    if user_string.islower():
        print('The letters in the string are all lowercase.')

    # isupper(): Checks if all cased characters are uppercase.
    if user_string.isupper():
        print('The letters in the string are all uppercase.')

# Call the function.
if __name__ == '__main__':
    main()