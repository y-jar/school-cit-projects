///////////////////////////////
/*
	Name: park jones
	File Name:  Admit.Improved.Jones.Park.cs
	What it does: it gathers user input and using these requirements it will display whether the 
        student/user will be rejected or is Accepted:
    requirement1: A grade point average of 3.0 or higher, and an admission test score of at least 60
    requirement2: A grade point average of less than 3.0, and an admission test score of at least 80
**UPDATE**
this program now comes with input testing
*/
///////////////////////////////
using System;
using static System.Console;

namespace Admission_JonesPark
{
    class Admission
    {
        public static void Main(String[] args)
        {
            //Cons
            const string IS_ADMITTED = "Accept";
            const string NOT_ADMITTED = "Reject";
            const int GPA_MAX = 4;
            const int SCORE_MAX = 100;
            //vars
            float studentGPA=0;
            float studentAdmissionTestScore=0;
            string? userInput;

            //new loop
            bool SenteWortTrueFalse=true;
            while (SenteWortTrueFalse)
            {
                ///////////////////////////////////////////////////////////////////////////////////
                //get user input then use two loops to validate..
                //gpa test
                bool trueOrBalzForBoth=true;
                while (trueOrBalzForBoth)
                {
                    //
                    WriteLine("Enter your GPA(grade point average).. ");
                    userInput = ReadLine();
                    studentGPA = Convert.ToSingle(userInput);//converting to a float
                    if (studentGPA >= 0 && studentGPA <= GPA_MAX)
                    {
                        trueOrBalzForBoth = false;
                    }
                }

                //test score test
                trueOrBalzForBoth = true;
                while (trueOrBalzForBoth)
                {
                    //
                    WriteLine("Enter your Admission test score.. ");
                    userInput = ReadLine();
                    studentAdmissionTestScore = Convert.ToSingle(userInput);//converting to a float
                    if (studentAdmissionTestScore >= 0 && studentAdmissionTestScore <= SCORE_MAX)
                    {
                        trueOrBalzForBoth=false;
                    }
                }
                ///////////////////////////////////////////////////////////////////////////////////

                ///////////////////////////////////////////////////////////////////////////////////
                //determine whether if user is admitted
                bool Results = AdmissionChecker(studentGPA, studentAdmissionTestScore);//calling method to determine if valid
                if (Results == true)//if true; good, if false; bad.
                {
                    WriteLine("Admission value is: {0}", IS_ADMITTED);
                }
                else if (Results == false)
                {
                    WriteLine("Admission value is: {0}", NOT_ADMITTED);
                }
                ///////////////////////////////////////////////////////////////////////////////////

                ///////////////////////////////////////////////////////////////////////////////////
                //prompt if user wants to enter more data, LOOP
                bool leaveNestedWhile =true;
                while (leaveNestedWhile)
                {
                    //prompt
                    WriteLine("do you wish to enter more student data? y or n");
                    userInput= ReadLine();
                    switch(userInput)
                    {
                        case "y"://they wish to continue
                            leaveNestedWhile = false;
                            break;
                        case "n"://they do not want to continue
                            SenteWortTrueFalse = false;
                            leaveNestedWhile = false;
                            break;
                        default://invalid input
                            WriteLine("it seemeth you have not entered 'y' or 'n'.. try again!");
                            break;
                    }
                }//end of while
                ///////////////////////////////////////////////////////////////////////////////////

            }//end of main While
            //end
            WriteLine("The program has ended");
        }//end of main

        private static bool AdmissionChecker(float studentGPA, float studentAdmissionTestScore)
        {
            //consts
            const float GPA_REQ3P0 = 3.0f;
            const Int32 SCORE_MIN_REQ_60 = 60;
            //if GPA and ATS are not within paramiters it will remain false and return
            bool inOrNot = false;
            if (studentGPA >= GPA_REQ3P0 && studentAdmissionTestScore >= SCORE_MIN_REQ_60)//requirement 1
            {
                inOrNot = true;
            }
            else if (studentGPA < 3.0 && studentAdmissionTestScore >= 80)//requirement 2
            {
                inOrNot = true;
            }
            return inOrNot;//return user results as a boolean
        }//end of checker
    }//end of class
}
