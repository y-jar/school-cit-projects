///////////////////////////////
/*
	Name: Park jones
	File Name: HW06-JonesPark.cs
	What it does: this program entere the user's choice in dimensions of a room
    and calculates the price of a paint job of $6 per foot.
*/
///////////////////////////////
using System;
using static System.Console;

namespace PaintingEstimate
{
    public class Program
    {
        //cons
        const int PRICE_PER_FOOT= 6;
        const int HEIGHT = 9;// in feet

        public static void Main(string[] args)
        {
            //vars
            double lengthOfRoom = 0;
            double widthOfRoom = 0;
            bool isValidInput=false;
            double costOfJob = 0;
            //prompt
            while (!isValidInput)
            {
                //get data
                try
                {
                    WriteLine("Enter the room's Length in feet: ");
                    lengthOfRoom=double.Parse(ReadLine());
                    WriteLine("Enter the room's Width in feet: ");
                    widthOfRoom = double.Parse(ReadLine());

                    isValidInput=true;
                }
                catch (Exception)
                {
                    WriteLine("Enter a valid value");
                }
            }//end of prompt loop

            //calc the mesurments to the price
            costOfJob = ComputeCostOfJob(lengthOfRoom,widthOfRoom);

            //display the final price
            WriteLine($"the cost of the job is ${costOfJob}");
        }//end of main

        public static double ComputeCostOfJob(double length, double width)
        {
            //vars
            double area=0;
            double price=0;

            //calc total area of walls
            area=2*(length*HEIGHT)+2*(width*HEIGHT);

            //return
            price=area*PRICE_PER_FOOT;
            return price;
        }//end of ComputeCostOfJob
    }//end of program
}//end of PaintingEstimate
