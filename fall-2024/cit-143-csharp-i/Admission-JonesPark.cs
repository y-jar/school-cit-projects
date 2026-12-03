
/*
	Name: Park Jones
	File Name: Admission-JonesPark.cs
	What it does: it gathers user input and using these requirements it will display whether the 
        student/user will be rejected or is Accepted:
    requirement1: A grade point average of 3.0 or higher, and an admission test score of at least 60
    requirement2: A grade point average of less than 3.0, and an admission test score of at least 80
*/
using System;
using static System.Console;

namespace Admission_JonesPark
{
    class Admission
    {
        public static void Main(String[] args)
        {
            //Cons
            string IS_ADMITTED = "Accept";
            string NOT_ADMITTED = "Reject";
            //vars
            float studentGPA;
            float studentAdmissionTestScore;
            string? userInput;

            WriteLine("Enter your GPA(grade point average).. ");
            userInput = ReadLine();
            studentGPA = Convert.ToSingle(userInput);//converting to a float
            WriteLine("Enter your Admission test score.. ");
            userInput = ReadLine();
            studentAdmissionTestScore = Convert.ToSingle(userInput);//converting to a float

            //determine whether if user is admitted
            bool Results = AdmissionChecker(studentGPA,studentAdmissionTestScore);//calling method to determine if valid
            if (Results == true)//if true; good, if false; bad.
            {
                WriteLine("Admission value is: {0}",IS_ADMITTED);
            }else if (Results == false)
            {
                WriteLine("Admission value is: {0}",NOT_ADMITTED);
            }
        }

        private static bool AdmissionChecker(float studentGPA,float studentAdmissionTestScore)
        {
            //if GPA and ATS are not within paramiters it will remain false and return
            bool inOrNot=false;
            if (studentGPA >= 3.0 && studentAdmissionTestScore>=60)//requirement 1
            {
                inOrNot = true;
            }else if(studentGPA < 3.0 && studentAdmissionTestScore >= 80)//requirement 2
            {
                inOrNot = true;
            }
            return inOrNot;//return user results as a boolean
        }
    }
}
