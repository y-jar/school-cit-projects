# Park Jones
# CIT 120: Computational Thinking (4236_C0Z1)
# 3/23/2024 as of start
# This program is made to process the input of user to write tasks/notes in a txt file named Notes120.txt

#Global veriables
PROMPT1 = 'Enter your task/notes, when done enter an uppercase Q: '
PROMPT2 = 'Enter the priority #(1-5), 1 most important, 5 being least: '
PROMPT3 = 'You have enterd all of your tasks/notes!'
PRIORITY_LEVELS = ['1','2','3','4','5']
user_task_input = 'start'
task_priority = '1'
task_track_total = 0


#open 'Notes120.txt'
note_file = open('Notes120.txt', 'w')
#loop ask user to lists to-do's
while user_task_input != 'Q':
    #save each task in 'Notes120.txt'
    user_task_input = input(PROMPT1)
    #if user doesn't enter 'Q', continue to enter the priority
    if user_task_input != 'Q':
        #loop controller 'priority_validation' for validation
        priority_validation = False
        while not priority_validation:
            #user input for priority #
            priority_value = input(PROMPT2)
            #if user enters a number 1-5 it will break the loop and restart
            if priority_value in PRIORITY_LEVELS:
                note_file.write(user_task_input + '\n')
                note_file.write(priority_value + '\n')
                #add to total
                task_track_total += 1
                #break
                priority_validation = True
            else:
                print('you have not entered a valid priority value. please enter a valid number')
    #
note_file.close()
print('\n',PROMPT3)
print(f'you made a total of {task_track_total} task/note(s)')
#print all tasks by highest priority (1) to lowest priority (5)
for n in range(5):
    #set actual priority equal to 1, then 2, then 3, then 4, then 5
    actual_priority = str(n + 1)
    print('In priority #' + actual_priority + ', the tasks/notes are:')
    #for each priority level (1,2,3,4,5) read every task in the file and only print the tasks where priority = 1, then 2 and so on
    read_task = 'something'
    note_file = open('Notes120.txt', 'r')
    while read_task != '':
        #read 2 lines of the file at a time, set 'task' = to the user input task, and set 'task_priority' = to the user input priority
        read_task = note_file.readline()
        task_priority = note_file.readline()
        #print(task_priority.rstrip('\n'))
        #print(actual_priority.rstrip('\n'))
        #
        #when done print out tasks, order by priority
        if actual_priority == task_priority.rstrip('\n'):
            print('--->   ' + read_task.rstrip('\n'))
    if read_task == '':
        print('---Nothing in this catagory---')
    note_file.close()
#close 'Notes120.txt'

