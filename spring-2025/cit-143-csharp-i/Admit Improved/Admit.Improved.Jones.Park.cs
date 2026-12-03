///////////////////////////////
/*
	Name: park jones
	File Name: Admit.Improved.Jones.Park.cs
	What it does: This program will collect user gpa and score and validate and see if the 
    student is accepted or rejected using simple comparisons in if statments.
    statments:
    
    A grade point average of 3.0 or higher, and an admission test score of at least 60
    A grade point average of less than 3.0, and an admission test score of at least 80
    If the student does not meet either of the qualification criteria, display "Reject".
*/
///////////////////////////////
using System;
using System.Text.RegularExpressions;
using static System.Console;

namespace Admit_Improved
{
    public class Program
    {
        //cons
        const string NOT_ADMITTED = "Reject", ADMITTED = "Accept";//use to display results
        const float TEST_SCORE_POINTS_MAX = 100, TEST_SCORE_CHECK_TOP = 80, TEST_SCORE_CHECK_BOTTOM = 60;//check TOP and BOTTOM are for the final check if they are meets,
                                                                                                      //the test score max is for input validation
        // reiview Score vars names DONE (naming these where they dont sound like they are setting a "max" is hard, i tried)

        public static void Main(string[] args)
        {
            //vars
            float gpaStudent = 0, studentAdmissionTestScore = 0;//formatted vars from user "GPA AND TEST SCORE Inputs" in while loop
            bool userStaysInLoop = true;
            while (userStaysInLoop)
            {
                //vars
                string userInputExit = "y";
                bool userEnteredSomethingValid = false;//for input handeling for loop

                //user enter data check
                while (userStaysInLoop && !userEnteredSomethingValid)
                {
                    //obj, it just works
                    Regex CheckSpecialChars = new Regex(@"^[+-]?\d+(\.\d+)?$");//sets the values in string to see if matched antthing in it's formating
                    //prompt
                    string gpaInput, testScoreInput;
                    Write("Enter student GPA: ");
                    gpaInput = ReadLine();
                    Write("Enter student test score: ");
                    testScoreInput = ReadLine();

                    //check for special charictures*
                    if (!CheckSpecialChars.IsMatch(testScoreInput)
                        ||!CheckSpecialChars.IsMatch(gpaInput))//if user enters a value that is in the object, it will be true and display the user error
                    {
                        //display user error
                        WriteLine("Plase enter a values that are valid");
                    }else
                    {
                        //set values
                        gpaStudent = float.Parse(gpaInput);
                        studentAdmissionTestScore=float.Parse(testScoreInput);
                    }
                    if(gpaStudent <= 5 && studentAdmissionTestScore <= TEST_SCORE_POINTS_MAX)
                    {
                        //exit the valid loop
                        userEnteredSomethingValid = true;
                    }
                    else
                    {
                        WriteLine("please enter values that are within normal situations :)");
                    }
                }//end of second while loop

                //check if meets
                if ((gpaStudent>=3.0&&studentAdmissionTestScore>= TEST_SCORE_CHECK_BOTTOM) ||(gpaStudent<3.0&&studentAdmissionTestScore>= TEST_SCORE_CHECK_TOP))
                {
                    //if any pass, display as 'Accept'
                    WriteLine(ADMITTED);
                }
                else
                {
                    //not admitted outcome
                    WriteLine(NOT_ADMITTED);
                }//end of if

                //ask user if they wish to quit with a while loop (enter cap or no cap Y||N for an exit of the main loop)
                bool stayExitSent = true;
                while (stayExitSent)
                {
                    WriteLine("Do you wish to stay? (Enter y for Yes, and n for No): ");
                    userInputExit= ReadLine();
                    switch(userInputExit)
                    {
                        case "y":
                            stayExitSent= false;
                            break;
                        case "Y":
                            stayExitSent = false;
                            break;
                        case "n":
                            stayExitSent = false;
                            userStaysInLoop = false;
                            break;
                        case "N":
                            stayExitSent = false;
                            userStaysInLoop = false;
                            break;
                        default:
                            WriteLine("enter a valid answer");
                            break;
                    }
                }//end of exit while
            }//end of prime while loop
        }//end of main
    }//end of program
}//end of Admit_Improved
