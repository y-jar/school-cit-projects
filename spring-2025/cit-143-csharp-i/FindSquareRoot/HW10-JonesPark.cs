/*
	Name: park jones
	File Name: HW10-JonesPark.cs
	What it does: This program will take user input and calculate 
    the square root of said input, and display it.
*/

using System;
using static System.Console;

namespace FindSquareRoot
{
    public class Program
    {
        public static void Main(string[] args)
        {
            //vars
            WriteLine("Enter a Number to square root: ");//prompt, and then get user string and convert(and check if they are valid)
            string userInputedString = ReadLine();
            double esRootedInput = 0;//final value

            //validate user input when converting
            try
            {
                //try converting then check if valid(if not negetive do if and set esRootedInput as the rooted value)
                if (double.TryParse(userInputedString, out double userNum))
                {
                    if (userNum < 0)
                    {
                        throw new ApplicationException("Number can't be negative.");//at end of try, will display the exeption if this happend
                        esRootedInput=0;
                    }
                    else
                    {
                        esRootedInput = Math.Sqrt(userNum);//using the math class get the square root of userNum
                        WriteLine($"The square root of {userNum} is {esRootedInput}");//output final value
                    }//end of If ii
                }
                else
                {
                    Write("invalid input.");
                    esRootedInput=0;
                }//end of if i
            }//end of try
            catch (Exception ex)//exeption messaging :P
            {
                Console.WriteLine(ex.Message);
            }//end of try catch
        }//end of main
    }//end of program class
}//end of namespace
