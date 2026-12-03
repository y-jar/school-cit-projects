//
/*
Write an application for Chapa’s Car Care Shop called 
CarCareChoice that shows a user a list of available services:

    oil change
    tire rotation
    battery check
    brake inspection

Allow the user to enter a string that corresponds to one of the 
options, and display the option and its price as $25, $22, $15, or $5, accordingly. 
Display an error message if the user enters an invalid item.

An example of the program is shown below:

oil change
tire rotation
battery check
brake inspection
Enter selection >> tire rotation
tire rotation price is $22

*/
//

import java.util.Arrays;
import java.util.Scanner;

public class CarCareChoice {
    //
    private static final int[] optionsPrices={25, 22, 15, 5};
    private static final String[] optionsList={"oil change","tire rotation","battery check","brake inspection"};
    public static void main(String[]args){
        //
        Scanner input=new Scanner(System.in);
        for (String option : optionsList) {
            System.out.println(option);
        }
        System.out.print("Enter selection >> ");
        String userChoice=input.nextLine();

        //find if the user inputed a correct value
        boolean contains = Arrays.asList(optionsList).contains(userChoice);
        if(!contains){
            //error message
            System.out.println("You didn't enter a valid Service");
        }else{
            //find and print price
            int indexOfUserChoice= Arrays.asList(optionsList).indexOf(userChoice);
            int priceOfPickedOption=optionsPrices[indexOfUserChoice];
            System.out.println(userChoice+" price is $"+priceOfPickedOption);
        }
        input.close();
        //
    }
    //
}
