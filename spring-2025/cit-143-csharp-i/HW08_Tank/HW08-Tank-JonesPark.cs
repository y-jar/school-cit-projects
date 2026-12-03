///////////////////////////////
/*
	Name: Park jones
	File Name: HW08-Tank-JonesPark
	What it does: this program asks for user to enter the height and radius of a tank, and then the program will 
    display the top surf area, side surf area, and the total surf area in feet
*/
///////////////////////////////
using System;
using System.Runtime.CompilerServices;
using static System.Console;

namespace HW08_Tank
{
    public class Program
    {
        public static void Main(string[] args)
        {
            //vars
            double sendHeight=0, sendRadius=0;//main values for the tank obj
            bool userEnteredCorrectValues = false;
            string inputedHeight, inputedRadius;//user input

            //get user input for hight and radius
            while (!userEnteredCorrectValues)
            {
                //temp vars
                double tempHeight;
                double tempRadius;
                //enter values prompts
                WriteLine("Please enter height of the tank (feet): ");
                inputedHeight = ReadLine();
                WriteLine("Please enter radius of the tank (feet): ");
                inputedRadius = ReadLine();

                //check if they are valid
                if (double.TryParse(inputedHeight, out tempHeight) &&double.TryParse(inputedRadius,out tempRadius))
                {
                    if (tempHeight <= 0 && tempRadius <= 0)//checks if values are not realistic and displays if so
                    {
                        WriteLine("height and radius must be positive and not zero");
                    }
                    else
                    {
                        sendHeight = tempHeight;
                        sendRadius = tempRadius;
                        userEnteredCorrectValues =true;
                    }//end of if 2
                }//end of if
            }//end of user input loop

            //start tank obj
            Tank usersTank = new Tank(sendHeight, sendRadius);

            //calc areas with Tank's methods
            double topSurf = usersTank.TopSurfArea();
            double outSurf = usersTank.OutSurfArea();
            double totalSurfArea= usersTank.PaintSurfArea();

            //display results
            WriteLine($"Top surface area: {topSurf:F2} square feet");//displays the top surf with some formatting
            WriteLine($"Outside surface area: {outSurf:F2} square feet");//displays the side surf with some formatting
            WriteLine($"Total area to paint: {totalSurfArea:F2} square feet");//displays the total surf with some formatting
        }//end of Main
    }//end of program class

    //Tank
    public class Tank
    {
        //vars
        private const double PI = 3.141592653589793;
        public double sentHeight;
        public double sentRadius;


        //constructor for obj args
        public Tank(double height, double radius)
        {
            //set values
            sentHeight = height;
            sentRadius = radius;
        }

        
        //surf area of tank
        public double TopSurfArea()
        {
            return PI*sentRadius*sentRadius;//this is the calculated surf area of the 'lid' of the tank
        }

        //OutSide Surf area calc
        public double OutSurfArea()
        {
            return 2 * PI*sentRadius*sentHeight;//this calcs the total outside surf area
        }

        //calc the total painting surf area
        public double PaintSurfArea()
        {
            return TopSurfArea() * OutSurfArea();//calcs surf area via math lol
        }
    }//end of Tank Class
}//end of namespace
