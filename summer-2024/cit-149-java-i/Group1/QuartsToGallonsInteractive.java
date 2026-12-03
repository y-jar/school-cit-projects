// Write your code here

import java.util.Scanner;

public class QuartsToGallonsInteractive
{
    public static void main(String[] args)
    {
        final int QUARTS_IN_GALLON = 4;
        //int quartsNeeded = 18;
        //--------------------
        //get user input
        Scanner input = new Scanner(System.in);
        System.out.print("Enter quarts needed >> ");
        int quartsNeeded = input.nextInt();
        //
        int gallonsTotal = quartsNeeded / QUARTS_IN_GALLON;
        int remainingQuarts = quartsNeeded % QUARTS_IN_GALLON;
        //----------------------------------------------------
        System.out.print("A job that needs " + quartsNeeded + " quarts requires " + gallonsTotal + " gallons plus " + remainingQuarts + " quarts.");
        input.close();
    }
}