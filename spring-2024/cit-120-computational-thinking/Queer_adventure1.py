




def print_prompt():
    print('hello, in this we will have 3 outcomes with more to come..')

#3 outcomes
def chapter1(outcome):
    print('work it girl :3')
    valid_outcomes = ['yes', 'no', 'your mom is']
    #outcomes, yes, no, your mom is
    usersays = str(input('are you gay?[yes][no]: '))
    while usersays not in valid_outcomes:
        print('try again')
        usersays = str(input('Silly, are you gay?[yes][no]: '))
    return usersays

def outcomechpt1_print(outcomechpt1):
    valid_outcomes = ['yes', 'no', 'your mom is']
    while outcomechpt1 in valid_outcomes:
        if outcomechpt1 == valid_outcomes[0]:
            print("Oh? a queer? twinsies!")
            break
        elif outcomechpt1 == valid_outcomes[1]:
            print("sucks to not suck buckaroo")
            break
        elif outcomechpt1 == valid_outcomes[2]:
            print("well arn't you just sooooo... whitty")
            break

def main():
    print_prompt()
    #------------chapter-1--------------
    outcomechpt1 = chapter1('the_outcome')
    outcomechpt1_print(outcomechpt1)
    #------------chapter-2--------------
    

















#call start
main()