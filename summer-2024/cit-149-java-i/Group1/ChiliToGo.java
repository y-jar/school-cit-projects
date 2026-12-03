//
import java.util.Scanner;
public class ChiliToGo 
{
    //
    public static void main(String[] args)
    {
        //
        final int ADULT_MEAL_PRICE = 7;
        final int CHILD_MEAL_PRICE = 4;
        //
        Scanner input = new Scanner(System.in);
        System.out.print("enter the number of adult meals: ");
        int adultMealsOrdered = input.nextInt();
        System.out.print("enter the number of child meals: ");
        int childMealsOrdered = input.nextInt();
        input.close();
        //
        float adultMealsTotal = adultMealsOrdered * ADULT_MEAL_PRICE;
        float childMealsTotal = childMealsOrdered * CHILD_MEAL_PRICE;
        float grandTotal = childMealsTotal + adultMealsTotal;
        System.out.println(adultMealsOrdered + " adult meals was ordered for $" + ADULT_MEAL_PRICE);
        System.out.println("    the total is: $" + adultMealsTotal);
        System.out.println(childMealsOrdered + " child meals was ordered for $" + CHILD_MEAL_PRICE);
        System.out.println("    the total is: $" + childMealsTotal);
        System.out.println("the grand total is: $" + grandTotal);
        //
    }
    //
}
