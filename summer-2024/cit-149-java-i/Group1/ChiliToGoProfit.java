//
import java.util.Scanner;
public class ChiliToGoProfit 
{
    //
    public static void main(String[] args)
    {
        //
        final float ADULT_MEAL_PRICE = 7;
        final float CHILD_MEAL_PRICE = 4;
        final float MEAL_PRICE_ADULT = 4.35f;
        final float MEAL_PRICE_CHILD = 3.10f;
        //
        Scanner input = new Scanner(System.in);
        System.out.print("enter the number of adult meals: ");
        float adultMealsOrdered = input.nextInt();
        System.out.print("enter the number of child meals: ");
        float childMealsOrdered = input.nextInt();
        input.close();
        // renenue
        float adultMealsTotal = adultMealsOrdered * ADULT_MEAL_PRICE;
        float childMealsTotal = childMealsOrdered * CHILD_MEAL_PRICE;
        float totalRevenue = childMealsTotal + adultMealsTotal;
        // calc production cost
        float adultProductionCost = adultMealsOrdered * MEAL_PRICE_ADULT;
        float childProductionCost = childMealsOrdered * MEAL_PRICE_CHILD;
        float totalProductionCost = adultProductionCost + childProductionCost;
        // profit
        float profitOfChild = childMealsTotal - childProductionCost;
        float profitOfAdult = adultMealsTotal - adultProductionCost;
        float totalProfit = totalRevenue - totalProductionCost;
        //
        System.out.println(adultMealsOrdered + " adult meals was ordered for $" + ADULT_MEAL_PRICE);
        System.out.println("    the total is: $" + adultMealsTotal);
        System.out.println(childMealsOrdered + " child meals was ordered for $" + CHILD_MEAL_PRICE);
        System.out.println("    the total is: $" + childMealsTotal);
        System.out.println("the grand total is: $" + totalRevenue);
        System.out.println("profits:\n  Adult profit is $" + profitOfAdult + "\n Child profit is $" + profitOfChild + "\nTotal profit is $" + totalProfit);
        //end
    }
    //
}
