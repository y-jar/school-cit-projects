///////////////////////////////
/*
	Name: Park jones
	File Name: HW06-JonesPark.cs
	What it does: this program calculates the price of painting a room using methods, Main, and calcAreaAndPrice.
the area is calculated and run with to find the total price with $6 per foot.
*/
///////////////////////////////
using System;
using static System.Console;
namespace PaintingEstimate
{
	//
	class PaintingEstimateClass
	{
		public const int heightOfRoom = 9;
		public const int priceOfJobPerFoot = 6;
		public static void Main(string[] args)
		{
			//Vars
			
            string? userInput;
			double inputConvertedlength, inputConvertedWidth;
			double finalPrice;
			
            //prompt
            Write("Please enter the Length(1) and Width(2) of your room to find the price\n1) length >> ");
            userInput = ReadLine();
            inputConvertedlength = Convert.ToDouble(userInput);//convert
			Write("\n2) Width >> ");
			userInput = ReadLine();
			inputConvertedWidth = Convert.ToDouble(userInput);//convert

			//send data to calcAreaAndPrice
			finalPrice = calcAreaAndPrice(inputConvertedlength, inputConvertedWidth);

			//print the results
			WriteLine("Your final price is {0}", finalPrice);
        }
		public static double calcAreaAndPrice(double lVar, double wVar)
		{
			//vars
			double areaOfRoom;
			double price;

			//calc area
			areaOfRoom = 2 * heightOfRoom * (lVar+wVar);

			//calc price
			price = areaOfRoom * priceOfJobPerFoot;

			//return
			return price;
		}
    }
}