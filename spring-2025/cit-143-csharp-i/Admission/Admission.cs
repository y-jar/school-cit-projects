///////////////////////////////
/*
	Name: park jones
	File Name: Admission.cs
	What it does: This program will collect user gpa and score and validate and see if the 
    student is accepted or rejected using simple comparisons in if statments.
*/
///////////////////////////////
using System;
using static System.Console;

namespace Admission
{
    public class Program
    {
        //Cons
        const string NOT_ADMITTED = "Reject", ADMITTED = "Accept";
        const float GPA_AVE = 3.0f, GPA_MAX= 4.0f, SCORE_MAX = 100,SCORE_MID=80, SCORE_MIN= 60;// reiview Score vars names, and remove gpa max and ave
        
        public static void Main(string[] args)
        {
            //vars
            float gpaStudent = 0, studentAdmissionTestScore = 0;
            string gpaInput, testScoreInput;
            bool validInputs= false;

            //get user input and format+ some handeling
            while(validInputs==false){
                //loop until user enters valid values
                try
                {
                    //
                    //prompts
                    Write("Enter student GPA: ");
                    gpaInput = ReadLine();
                    Write("Enter student test score: ");
                    testScoreInput = ReadLine();

                    //test if valid
                    gpaStudent= Convert.ToSingle(gpaInput);
                    studentAdmissionTestScore= Convert.ToSingle(testScoreInput);
                    if ((gpaStudent <= GPA_MAX) && studentAdmissionTestScore <= SCORE_MAX)
                    {
                        validInputs = true;
                    }
                    else
                    {
                        WriteLine("User input was invalid, try again :)");
                    }
                }
                catch
                {
                    WriteLine("User input was invalid, try again :)");
                }
                
            }
            ///////////////////////////////
            ///INCREESE COMMENTS
            //check if it is meets
            if ((gpaStudent >= GPA_AVE && studentAdmissionTestScore >=SCORE_MIN)||
                (gpaStudent < GPA_AVE && studentAdmissionTestScore >= SCORE_MID))
            {
                //if any pass, display as 'Accept'
                WriteLine(ADMITTED);
            }
            else
            {
                //not admitted outcome
                WriteLine(NOT_ADMITTED);
            }//end of if
        }//end of main
    }//end of program
}//end of namespace
