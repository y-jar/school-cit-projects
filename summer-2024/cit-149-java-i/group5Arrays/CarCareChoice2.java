//
/*
It might not be reasonable to expect users to type long 
entries such as "oil change" accurately. Copy the code from the 
CarCareChoice.java file into the CarCareChoice2.java file and modify 
the CarCareChoice class so that as long as the user enters the first 
three characters of a service, the choice is considered valid. 
Rename the class CarCareChoice2.

An example of the program is shown below:

oil change
tire rotation
battery check
brake inspection
Enter selection >> oil chnge
oil change price is $25

*/
//

import java.util.Scanner;

public class CarCareChoice2 {
    private static final int[] optionsPrices={25, 22, 15, 5};
    private static final String[] optionsList={"oil change","tire rotation","battery check","brake inspection"};

    public static void main(String[]args){
        //
        Scanner input=new Scanner(System.in);
        //display options
        for (String option : optionsList) {
            System.out.println(option);
        }

        //enter user input
        System.out.print("Enter selection >> ");
        String userChoice=input.nextLine().toLowerCase();//covert to lower case
        input.close();

        //find if the user inputed a correct value(first three characters)
        boolean validChoice=false;
        for(String optionElement : optionsList){
            //
            if(optionElement.substring(0, 3).equals(userChoice.substring(0, 3))){
                validChoice=true;
                int indexOfUserChoice=getindex(optionElement);
                //print final price
                System.out.println(optionElement + " price is $" + optionsPrices[indexOfUserChoice]);
                break;
            }
        }
        
        //check if it is an error
        if(!validChoice){
            //error message
            System.out.println("You didn't enter a valid Service");
        }
        //
    }

    //gets the index in the validate loop
    private static int getindex(String servicePick){
        //
        for(int i =0; i< optionsList.length;i++){
            if(optionsList[i].equals(servicePick)){
                return i;
            }
        }
        return -1; //if service is not found in der for loooooooop
    }
    //
}
