/*
	Name: park jones
	File Name: HW02-JonesPark.cs
	What it does: This program will accept user input via 3 prompts, for name, a value and a second value. 
		Then the program will add the sum of the two values and display it.
*/
using System;
using static System.Console;
class InteractiveAddition
{
	//main method
	static void Main()
	{
		//vars
		string name, firstString, secondString;//gathered from the console
		int first, second, sum;//used during/after converting

		//gather data for name and first int
		Write("Enter your name... ");
		name = ReadLine();
		Write("Hello {0}! Enter the first integer... ", name);
		firstString = ReadLine();
		first =Convert.ToInt32(firstString);

		//gather data for second int
		Write("Enter the second integer... ");
		secondString = ReadLine();
		second = Convert.ToInt32(secondString);

		//calc result, then display
		sum = first + second;
		WriteLine("{0}, the sum of {1} and {2} is {3}", name, first, second, sum);
	}
}