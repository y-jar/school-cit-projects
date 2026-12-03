# Park Jones
# CIT 120: Computational Thinking (4236_C0Z1)
# 3/15/2024 as of start
# This program is made to calculate the average grade of three test scores-
# ^^^useing four functions

#constants
passingValue = 60
score1,score2,score3 = [1, 2, 3]

def get_tests():
    #get user input (test1,test2,test3)
    test1 = float(input("Please enter the grade for Test 1: "))
    test2 = float(input("Please enter the grade for Test 2: "))
    test3 = float(input("Please enter the grade for Test 3: "))
    return [test1,test2,test3]

def calc_average(score1,score2,score3):
    #calc average
    avgGrade = (score1+score2+score3)/3
    return avgGrade
    
def determine_grade(avgGrade):
    #based on average, find if passing or failing. (passingValue, avgGrade)
    if avgGrade > passingValue:
        return "passing"
    else: "failing"

def main():
    #get input
    score1,score2,score3 = get_tests()
    #calc average
    avgGrade = calc_average(score1,score2,score3)
    print(score1,score2,score3)
    #determine grade
    grade = determine_grade(avgGrade)
    #display final results
    print(f"Your average grade is {avgGrade:.2f},")
    print(f" you have {grade} grade.")
#call
main()
