
import java.util.Scanner;
public class Eggs 
{
    //
   public static void main(String[] args)
   {
       //
       final float DOZEN_EGGS_PRICE = 3.25f;
       final float SINGLE_EGG_PRICE = 0.45f;
       final int EGG_DOZEN_AMOUNT = 12;
       //-----------------------------------
       //input
       Scanner input = new Scanner(System.in);
       System.out.print("Enter your amount >> ");
       int orderedEggs = input.nextInt();
       //--------------------------------
       //display and calc total price
       int totalDozens = orderedEggs / EGG_DOZEN_AMOUNT;
       int remainingSingleEggs = orderedEggs % EGG_DOZEN_AMOUNT;
       float totalPrice = (remainingSingleEggs * SINGLE_EGG_PRICE) + (totalDozens * DOZEN_EGGS_PRICE);
       //---------------------------------------------------------------------------------------------
       //rounding; i really dont understand this part :P
       totalPrice = (float) (Math.ceil(totalPrice * 100) / 100);
       System.out.print("You ordered " + orderedEggs + " eggs." + " That's " + totalDozens + " dozen at $" + DOZEN_EGGS_PRICE + " per dozen and " + remainingSingleEggs + " loose eggs at " + SINGLE_EGG_PRICE + " cents each for a total of $" + totalPrice + ".");
       //end
       input.close();
   }
    //
}