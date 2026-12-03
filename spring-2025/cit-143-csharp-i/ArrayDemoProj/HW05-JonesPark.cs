///////////////////////////////
/*
	Name: park jones
	File Name: HW05-JonesPark.cs
	What it does: this program presents the user with options until they choose to quit:
    1. View the list from the first to the last position
    2. View the list from the last to the first position (without altering the array)
    3. Choose a specific position in the array to view
    4. Quit the application
*/
///////////////////////////////

using System;
using static System.Array;
using static System.Console;

namespace ArrayDemoProj
{
    public class ArrayDemo
    {
        public static void Main(string[] args)
        {
            //vars
            int[] numbers = { 7, 6, 3, 2, 10, 8, 4, 5, 9, 1 };
            string prompt = "/\n(1) to view the list in order from the first to last position in the stored array" +
                "\n(2) to view the list in order from the last to first position" +
                "\n(3) to choose a specific position to view" +
                "\n(4) to quit the application.\n/", enterPrompt = "\n\rEnter a value: ";
            string? userInput="";
            int pickedValue=0;
            bool ifPickedValueLeave = false;

            //prompt
            WriteLine(prompt);

            //body loop
            while (!ifPickedValueLeave)
            {
                //prompt and gather starting data
                try
                {
                    Write(enterPrompt);
                    userInput = ReadLine();
                    pickedValue = Convert.ToInt32(userInput);
                }
                catch (Exception e)
                {
                    WriteLine("Please enter a value of 1-4");
                }

                //do what user requests
                switch(pickedValue)
                {
                    case 1://view the list in order from the first to last position in the stored array
                        WriteLine("The order from first to last position is : ");
                        foreach (int ele in numbers)
                        {
                            Write(ele +", ");
                        }
                        break;

                    case 2://view the list in order from the last to first position
                           //(without permanently changing in order of the array)
                        for(int ind = numbers.Length -1; ind >=0; ind--)
                        {
                            Write(numbers[ind] +", ");
                        }
                        break;

                    case 3://(3) to choose a specific position to view
                        //prompt
                        Write("\nEnter a position that you wish to view(1-10): ");

                        //checks and displays the result dpending on whether it was a position valid or not.
                        userInput = ReadLine();
                        int positionPicked;
                        bool isPositionThere = int.TryParse(userInput, out positionPicked);
                        if (isPositionThere && positionPicked >= 1 && positionPicked <= 10)
                        {
                            WriteLine($"The value at position {positionPicked} is: {numbers[positionPicked-1]}!");
                        }
                        else
                        {
                            WriteLine("Seems like you entered a position that wasn't 1 though 10");
                        }
                        break;

                    case 4://(4) to quit the application
                        ifPickedValueLeave =true;//exit value
                        WriteLine("Goodbye!");
                        break;

                    default:
                        WriteLine("Invalid option");
                        break;
                }//end of switch
            }//end of body loop
        }//end of main
    }//end of ArrayDemo 
}//end of ArrayDemoProj
