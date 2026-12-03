// Write your code here
import java.util.Scanner;
public class InchesToFeetInteractive
{
    //
    public static void main(String[] args)
    {
        //
        final int INCHES_IN_FOOT = 12;
        //----------------------------
        //input
        Scanner input = new Scanner(System.in);
        System.out.print("Enter inches >> ");
        int inches = input.nextInt();
        //---------------------------
        float totalFeet = inches / INCHES_IN_FOOT;
        float remainingInches = inches % INCHES_IN_FOOT;
        System.out.print(inches + " inche(s) is " + totalFeet + " feet and " + remainingInches + " inches");
        //end
        input.close();
    }
    //
}