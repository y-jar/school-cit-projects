///////////////////////////////
/*
	Name: park jones
	File Name: HW07-JonesPark.cs
	What it does: This program will accept an unknown amount of words from the user, and then
    sorts them in aphebetical order, and then displays them.
*/
///////////////////////////////
using System;
using static System.Console;

namespace SortWords
{
    public class Program
    {
        public static void Main(string[] args)
        {
            //tried to simplefy with an array, couldnt find how, or how to just place in an argument without complicating it
            //, so i used a list (Learned from googling)
            
            //Vars
            List<string> wordsToOrder = new List<string>();//holds all the words <:O
            string aWordToAdd="";//used to add to the list obj in the while loop
            string promptUser = "Enter a word, or press ZERO (0) to end this prompt: ";
            bool gateTheUser = false;//the while loop will run until true


            //do while loop will iterate until user enters 0, will enter data into wordsToOrder
            do
            {
                try//if user enters something crazy
                {
                    //checker var
                    bool isUserInputValid = false;


                    //prompt the user to enter a word or a zero
                    if (!gateTheUser)
                    {
                        Write(promptUser);//displays the prompt
                        aWordToAdd = Console.ReadLine();//sets up before adding to the list, first must check if 0
                    }//end of if


                    /*followed your advice from our code review, and added a switch that checks the many outcomes
                        of the user entering something, and error checking.

                        Also you may have noticed i have not added a checker for number values at the start or at any point.
                        this is because i know words can have numbers in them, some ecamples are:
                        "3D", "24/7", "7-Eleven", or even "M8" lol. and if this hypothetical user wants to use them, 
                        i dont see why not
                    */
                    switch(aWordToAdd)
                    {
                        case "0":
                            gateTheUser = true;
                            WriteLine("will now sort the words in alphabetical order \n");
                            break;
                        case "":
                            WriteLine("Please enter a word or ZERO (0)");
                            break;
                        case string word when word.Contains(" "):
                            WriteLine("A word does not contain spaces, please try again :)");
                            break;
                        default:
                            isUserInputValid=true;
                            break;
                    }//end of switch, now to set the values into wordsToOrder


                    //if isUserInputValid it will add
                    if(isUserInputValid && !gateTheUser)
                    {
                        wordsToOrder.Add(aWordToAdd);//adds to the object list
                        isUserInputValid =false;
                    }//end of if
                }
                catch { WriteLine("Enter a valid input"); }

            }while(!gateTheUser);//end of do while


            //check if user ended before any words were added, if not, will sort and display the list of users
            //  written words
            if (wordsToOrder.Count > 0)
            {
                //call SortAndDisplayWords using the array WordsToOrder
                SortAndDisplayWords(wordsToOrder);//sends the list
            }
            else
            {
                WriteLine("Seems you didn't enter anything, that's ok :)");
            }

        }//end of Main Method

        private static void SortAndDisplayWords(List<string> words)
        {
            //Final texts
            WriteLine("Here is your sortment of words in alphabetical order\n");
            words.Sort();//sorts them in alphabetical order
            foreach (string word in words)
            {
                Write(word + " ");
            }
            //display the results
        }//end of SortAndDisplayWords
    }//end of Program Class
}//end of SortWords
