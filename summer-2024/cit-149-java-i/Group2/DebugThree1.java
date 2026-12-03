// This class calculates a waitperson's tip
// as 15% of the bill
import java.util.Scanner;
public class DebugThree1
{
   public static void main(String args[])
   {
      //
      Scanner input = new Scanner(System.in);
      System.out.print("Enter the amount of your check >> ");
      double check1 = input.nextDouble();
      System.out.print("Enter the amount of your friend's check >> ");
      double check2 = input.nextDouble();
      input.close();
      //
      calcTip(check1);
      calcTip(check2);
      //
    }
    public static void calcTip(double bill)
    {
       final double RATE = 0.15;
       double tip = bill / RATE;
       System.out.println("The tip should be at least $" + tip);
    }
}
/*
// This class calculates a waitperson's tip
// as 15% of the bill
import java.util.Scanner;
public class DebugThree1
{
   public static void main(String args[])
   {
      double check1;
      double check2;
      Scanner input = new Scanner(System.in);
      System.out.print("Enter the amount of your check >> ");
      check1 = input.nextInt();
      System.out.print("Enter the amount of your friend's check >> ");
      check2 = inputnextInt();
      calcTip(check1);
      calcTip(check2);
    }
    public static void calcTip()
    {
       final doubel RATE = 0.15;
       double tip;
       tip = bill / RATE;
       System.out.println("The tip should be at least $" + tip);
    }
} 
*/