//
import java.util.Scanner;
public class TestSandwich {
    //
    public void main(String[] args){
        //
        String mainIngredientInput = "";
        String breadTypeInput = "";
        double priceInput = 0;
        Scanner inputIn = new Scanner(System.in);
        System.out.print("enter Main ingredient >>>");
        mainIngredientInput = inputIn.nextLine();
        System.out.print("enter Bread type >>>");
        breadTypeInput = inputIn.nextLine();
        System.out.print("enter price >>>");
        priceInput = inputIn.nextDouble();
        inputIn.close();
        //--------------set values at Sandwich.java
        Sandwich sandObject = new Sandwich();
        sandObject.setMainIngredient(mainIngredientInput);
        sandObject.setBread(breadTypeInput);
        sandObject.setPrice(priceInput);
        //------------------------------results
        System.out.println("You have ordered a "+sandObject.getMainIngredient()+" Sandwich on "+sandObject.getBread()+" Bread,\n and the price is: "+ sandObject.getPrice());
        //
    }
    //
}
