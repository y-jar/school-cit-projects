# Park Jones
# CIT 120: Computational Thinking (4236_C0Z1)
# 3/23/2024 as of start
# This program is made to process the input of user to write notes in a txt file named Notes120.txt

#Global veriables
prompt1 = 'Enter your task, when done enter Q: '
prompt2 = 'Enter the task priority(1-5), 1 being most important and 5 being least: '
Loop_blop = 'start'
task_priority = '1'
task = 'task'
#prompt user with instructions
#print(prompt1)
#open 'Notes120.txt'
note_file = open('Notes120.txt', 'w')

#loop ask user to lists to-do's
while Loop_blop != 'Q':
    #save each task in 'Notes120.txt'
    Loop_blop = input(prompt1)
    if Loop_blop != 'Q':
        Priority_value = input(prompt2)
        note_file.write(Loop_blop + '\n')
        note_file.write(Priority_value + '\n')

note_file.close()


#print all tasks by highest priority (1) to lowest priority (5)
for n in range(5):
    #set actual priority equal to 1, then 2, then 3, then 4, then 5
    actual_priority = str(n + 1)
    print('In priority #' + actual_priority + ', the tasks are:')
    #for each priority level (1,2,3,4,5) read every task in the file and only print the tasks where priority = 1, then 2 and so on
    read_task = 'something'
    note_file = open('Notes120.txt', 'r')
    while read_task != '':
        #read 2 lines of the file at a time, set 'task' = to the user input task, and set 'task_priority' = to the user input priority
        read_task = note_file.readline()
        task_priority = note_file.readline()
        #
        #print(task_priority.rstrip('\n'))
        #print(actual_priority.rstrip('\n'))
        #
        #when done print out tasks, order by [priority]
        if actual_priority == task_priority.rstrip('\n'):
            print('---' + read_task.rstrip('\n') + '---')
    if read_task == '':
        print('---Nothing in this catagory---')
    
    note_file.close()

#when done print out tasks, order by [priority]
#close 'Notes120.txt'

