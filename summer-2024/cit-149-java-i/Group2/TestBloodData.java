/*
Create an application named TestBloodData that declares 
two objects. Prompt the user for values for one, and use 
the default constructor values for the other. Display the 
details of both objects. Then change the values in the 
default object so it also uses the user’s values, and display 
the details for the object again to confirm the changes 
are made correctly.
An example of the program is shown below:

Enter blood type >> AB
Enter RH factor >> -
The blood is type O+
The blood is type AB+
The blood is type AB+
*/
import java.util.Scanner;
public class TestBloodData {
    //
    public static void main(String[]args){
        //locals
        String inputBlood;
        String inputRhFactor;
        //objects1
        Scanner input = new Scanner(System.in);
        BloodData bloodObject1 = new BloodData();
        //get user input
        System.out.print("Enter blood type: ");
        inputBlood = input.nextLine();
        System.out.print("Enter RH factor (+ or -): ");
        inputRhFactor = input.nextLine();
        input.close();
        //Set values & object2
        BloodData bloodObject2 = new BloodData(inputBlood, inputRhFactor);
        //Print results
        System.out.println("the blood is type "+ bloodObject1.getBloodType()+ bloodObject1.getRhFactor());
        System.out.println("the blood is type "+ bloodObject2.getBloodType()+ bloodObject2.getRhFactor());
        System.out.println("the blood is type "+ bloodObject2.getBloodType()+ bloodObject2.getRhFactor());
        //
        //
    }
    //
}
