///////////////////////////////
/*
	Name: park jones
	File Name: HW04-JonesPark.cs
	What it does: this program multiplies a set of numbers (1-10) by each iteration value (1-10). and displays the 
    results each iteration
*/
///////////////////////////////
using System;
using static System.Console;

namespace Multiply_1
{
    public class Program
    {
        public static void Main(string[] args)
        {
            //
            for (int i = 1; i <=10; ++i)//this loop will end when it iterates the 10th digit
            {
                
                for(int j = 1; j <=10; ++j)//this loop will multiply until it reaches the last part then it will end
                {
                    //
                    Write("{0} ",j*i);//this multiplies the index value with the other index value to get the multiplied result, then prints
                }
                WriteLine();//sep
                WriteLine();
                //debug
                //WriteLine(i);
            }
        }
    }
}
