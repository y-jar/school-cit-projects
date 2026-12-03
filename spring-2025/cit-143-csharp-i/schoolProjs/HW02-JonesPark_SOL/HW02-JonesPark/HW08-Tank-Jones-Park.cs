///////////////////////////////
/*
	Name: Park jones
	File Name: HW08_Tank_Jones_Park
	What it does: "..accepts height 
and radius of a "tank" from the user and prints the surface area of 
the top of the tank, the surface area of the outside of the tank, and 
the total of these two areas.."
*/
///////////////////////////////
using System;
using static System.Console;

namespace HW08_Tank_Jones_Park
{
    public class Program
    {
        public static void Main(string[] args)
        {
            //        
            //vars
            string? userInputString;
            float inputConvertedHeight, inputConvertedRadius;

            ///////////////////////////////
            ///get user input
            Write("Enter the height value(can have a decimal) >> ");
            userInputString=ReadLine();//entered height
            if (userInputString==null)
            {
                inputConvertedHeight = 0.0f;
            }
            else
            {
                userInputString = userInputString.Trim();
                inputConvertedHeight = float.Parse(userInputString);
            }
            Write("\nEnter the radius value(can have a decimal) >> ");
            userInputString =ReadLine();
            if (userInputString == null)
            {
                
                inputConvertedRadius = 0.0f;
            }
            else
            {
                userInputString = userInputString.Trim();
                inputConvertedRadius = float.Parse(userInputString);
            }
            //start object
            Tank TankObj1 = new Tank(inputConvertedHeight,inputConvertedRadius);

            ///print areas from object
            TankObj1.DisplayAllSurfArea();

            ///////////////////////////////
        }//end of main
    }//end of main class
    public class Tank
    {
        //fields
        private float height;
        private float radius;

        ///////////////////////////////
        ///constructor
        public Tank(float height, float radius)
        {
            this.height = height;
            this.radius = radius;
        }

        //find surface area of tank
        public float GetSurfAreaTop()
        {
            //
            return (float)(Math.PI * (radius * radius));
        }
        public float GetSurfAreaAround()
        {
            //
            return (float)(2 * Math.PI * radius * height);
        }
        public float GetSurfArea()
        {
            return 2*GetSurfAreaTop()+GetSurfAreaAround();
        }

        ///////////////////////////////
        ///print results
        public void DisplayAllSurfArea()
        {
            float areaTop =GetSurfAreaTop();
            float areaAround =GetSurfAreaAround();
            float areaTotal =GetSurfArea();
            Write("\n\tThe top surface area is {0}.",areaTop);
            Write("\n\tThe surface area around is {0}.",areaAround);
            Write("\n\tThe total surface area is {0} square feet.",areaTotal);
        }
        ///////////////////////////////
    }//end of tank
}//end of namespace
