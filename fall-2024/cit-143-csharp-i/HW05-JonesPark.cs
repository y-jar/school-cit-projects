///////////////////////////////
/*
	Name: park jones
	File Name: HW05-JonesPark.cs
	What it does: this program gives the user options on whether 
they wish to see the list in first-to-last format, last-to-first format, 
or find a specific element and see if it is in the list.
*/
///////////////////////////////

using System;
using static System.Array;
using static System.Console;
namespace ArrayPlace
{
    class ArrayDemo
	{
		public static void Main(string[] args)
		{
            //
            int[] NUMBERS = { 7, 6, 3, 2, 10, 8, 4, 5, 9, 1 };//
            bool keepGoing = true;
            int userConvertedChoice;
            string? userInput;
            string listDisplaying= String.Join(", ", NUMBERS);//used to just to display the list :P

            //prompt
            WriteLine("Enter values 1-4 to do:" +
                "\n(1) to view the list in order from the first to last position in the stored array" +
                "\n(2) to view the list in order from the last to first position" +
                "\n(3) to choose a specific position to view" +
                "\n(4) to quit the application." +
                "\n/// The List is {0}", listDisplaying);

            while (keepGoing == true)
			{
				Write("\nEnter # here >> ");
                userInput = ReadLine();
				userConvertedChoice = Convert.ToInt32(userInput);

                //do the options
                switch(userConvertedChoice)
                {
                    case 1://view the array normally
                        FirstToLast(NUMBERS);
                        break;
                    case 2://view the array in reverse order
                        LastToFirst(NUMBERS);
                        break;
                    case 3://pick a specific element in the array
                        //prompt user to enter a # that repesents the user side of the element
                        Write("\nEnter a value that is in the List :) >> ");
                        userInput = ReadLine();
                        userConvertedChoice = Convert.ToInt32(userInput);
                        UserPickElement(NUMBERS, userConvertedChoice);
                        break;
                    case 4://end the Loop
                        keepGoing = false;
                        break;

                    default://if they enter +4 or something..
                        WriteLine("Invalid option");
                        break;
                }

            //END   
			}
        }

        //methods to do the user's choice
        private static void FirstToLast(int[] NUMBERS)
        {
            //print the array elements from first to last
            WriteLine("the list displays as: ");
            for (int i = 0; i < NUMBERS.Length; i++) 
            {
                //write the element repesented as the index: i
                Write("{0}, ",NUMBERS[i]);
            }
            //END
        }

        //
        private static void LastToFirst(int[] NUMBERS)
        {
            //print the array/list in last-to-first order
            WriteLine("the list displays as: ");
            for(int i = NUMBERS.Length-1; i >= 0; i--)
            {
                //write the element repesented as the index: i
                Write("{0}, ", NUMBERS[i]);
            }
            
            //END
        }

        //
        private static void UserPickElement(int[] NUMBERS, int elePick)
        {
            bool found__QuestionMark=false;
            bool GateKeeper = true;

            //using elePick, find the matching value in the list
            while (GateKeeper)
            {
                for (int i = 0;i < NUMBERS.Length;i++)//checker
                {
                    //if user choice is found, it will break the loop.
                    if (NUMBERS[i] == elePick) 
                    { 
                        WriteLine("You picked a # in the list!: {0}", NUMBERS[i]);
                        found__QuestionMark = true; //answer the question
                        i += NUMBERS.Length;//break the condition
                    }
                    else { WriteLine("searching..");GateKeeper = false; }//exeption handeling... sorta
                }
            }
            if (found__QuestionMark == false)//checker
            {
                WriteLine("\nOops.. it seems you have enterd something that wasn't in the list");
            }
            //END
        }
    }
    //END
}