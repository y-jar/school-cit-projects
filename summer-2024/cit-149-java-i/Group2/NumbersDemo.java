//
import java.util.Scanner;
public class NumbersDemo 
{
    //
    public static void main(String[] args)
    {
        //
        Scanner input = new Scanner(System.in);
        System.out.print("Enter a number >>");
        int varOne = input.nextInt();
        System.out.print("Enter a number >>");
        int varTwo = input.nextInt();
        input.close();
        displayTwiceTheNumber(varOne);
        displayNumbersPlusFive(varOne);
        displayNumbersSquared(varOne);
        displayTwiceTheNumber(varTwo);
        displayNumbersPlusFive(varTwo);
        displayNumbersSquared(varTwo);
        //
    }
    //
    public static void displayNumbersSquared(int varIn)
    {
        //
        int varOut = varIn * varIn;
        System.out.println(varIn + " Squared is "+ varOut);
        //
    }
    public static void displayNumbersPlusFive(int varIn)
    {
        //
        int varOut = varIn + 5;
        System.out.println(varIn + " plus 5 is "+ varOut);
        //
    }
    public static void displayTwiceTheNumber(int varIn)
    {
        //
        int varOut = varIn * 2;
        System.out.println(varIn + " times 2 is "+ varOut);
        //
    }
    //
}
