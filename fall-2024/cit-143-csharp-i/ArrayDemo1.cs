/*
	Name: park
	File Name: ArrayDemo
	What it does: it does a thing
*/
namespace ArrayDemoCata
{
	using static System.Console;
	class ArrayDemo1
	{
		static void Main()
		{
			double[] payrate = { 13.00, 17.00, 19.12, 22.45 };

			//display using a loop
			for (int i = 0; i < payrate.Length; ++i)
			{
				WriteLine("pay rate is {0} is {1}",
					i, payrate[i].ToString("C"));
			}
		}
	}
}