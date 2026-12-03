# Park Jones
# CIT 120: Computational Thinking (4236_C0Z1)
# 3/20/2024 as of start
# This program is made to process requests(#Input) for each of a set Classes.
#classes: Pickle Ball, Water Aerobics, Kid Yoga, Prenatal Yoga, Silver Sneakers

#constants
NAMES_CLASS = ["Pickle Ball", "Water Aerobics", "Kid Yoga", "Prenatal Yoga", "Silver Sneakers"]
VALID_CLASS_INDEX = [1,2,3,4,5]

def prompt_print():
    print('here are a set of classes to choose from:')
    #options
    for iter in range(5):
        print('class ',iter+1,' is ',NAMES_CLASS[iter])
    print('enter the # for the class you want, and enter any # higher if you are done!')

def results_print(total_class):
    print("your summery:")
    #final output
    for iter in range(5):
        print(f'class #{iter+1}: {total_class[iter]} total request(s) for {NAMES_CLASS[iter]}')

def main():
    user_requestsInput = 1
    total_class = [0]*5
    prompt_print()
    #get user input 'user_requestsInput'
    while user_requestsInput in VALID_CLASS_INDEX:
        user_requestsInput = int(input('enter your choice: '))
        #add 'user_requestsInput' to 'total_class'
        if user_requestsInput in VALID_CLASS_INDEX:
            total_class[user_requestsInput-1] += 1
        else:
            break
    #print results
    results_print(total_class)

main()
