/*
this program accepts user input and adds it into a sum varible, additionally the userName var is used.
Wortwort :P
if there questions for me after any of my submissions, please contact me :)
*/
using System;// using things
using static System.Console;// using things

namespace HW02_JonesPark // a name for a group of things wortwort
{
    public class Program
    {
        public static void Main(string[] args)
        {
            //the "?" tells the project that the var has the chance of being Null
            String? userName, firstIntegerInputString, secondIntegerInputString;
            int firstIntegerInput, secondIntegerInput, sumOfInputIntegers;

            Write("Enter your name: ");//reading-with-eyes
            userName = ReadLine();//don't know why theres a squiggle under the ReadLine() method \(-^-)/
            Write("Hello {0},\n Enter the first integer ..... ", userName);//"{}" do things in 0123 order

            //first input
            firstIntegerInputString = ReadLine();
            firstIntegerInput = Convert.ToInt32(firstIntegerInputString);

            //second input
            Write("Enter second Integer .... ");
            secondIntegerInputString = ReadLine();
            secondIntegerInput = Convert.ToInt32(secondIntegerInputString);

            //calc
            sumOfInputIntegers = firstIntegerInput + secondIntegerInput;//adding

            //print result
            //long line ~down~ >:P
            WriteLine("{0}, the sum of {1}, and {2}, is {3}", 
                userName, firstIntegerInput, secondIntegerInput, sumOfInputIntegers);
        }
    }//END OF class.PROGRAM wortwort
}
