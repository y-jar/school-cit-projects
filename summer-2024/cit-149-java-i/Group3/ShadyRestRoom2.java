//
/*
Copy the contents of the ShadyRestRoom application 
into ShadyRestRoom2.java file and rename the class 
ShadyRestRoom2. Add a prompt to the ShadyRestRoom 
application to ask the user to specify a (1) lake 
view or a (2) park view, but ask that question only 
if the bed size entry is valid. Add $15 to the price 
of any room with a lake view. If the view value is 
invalid, display an appropriate message and assume that 
the price is for a room with a lake view.

An example of the program is shown below:

Menu

(1) Queen bed
(2) King bed
(3) Suite with a king bed and pull-out couch
Enter Selection (1, 2, or 3) >> 2
Please choose a view:
(1) a lake
(2) a park
Enter Selection (1 or 2) >> 1
You selected King bed with a lake view for $154

*/
//
import java.util.Scanner;
public class ShadyRestRoom2 {
    //
    public static void main(String[]args){
        //
        Scanner input = new Scanner(System.in);
        //MENU
        System.out.println("(1) Queen bed");
        System.out.println("(2) King bed");
        System.out.println("(3) Suite with a king bed and pull-out couch");
        //input
        System.out.print("Enter selection(1,2, or 3) >>> ");
        int userChoice = input.nextInt();

        //Switch 
        double price = 0.0;
        double queenPrice = 125.0;
        double kingPrice = 139.0;
        double suitePrice = 165.0;
        double lakePrice = 15.0;
        String roomChoice = "";
        switch (userChoice){
            //
            case 1:
            price = queenPrice;
            roomChoice = "Queen bed";
            break;
            case 2:
            price = kingPrice;
            roomChoice = "King bed";
            break;
            case 3:
            price = suitePrice;
            roomChoice = "Suite";
            break;
            default:
            price = 0.0;
            System.out.println("Invalid choice, the price is now set to $"+ price);
        }
        if (price > 0){
            //MENU
            System.out.println("please choose a view:");
            System.out.println("(1) a lake");
            System.out.println("(2) a park");
            System.out.print("Enter selection(1 or 2) >>> ");
            int userChoice2 = input.nextInt();
            //
            if (userChoice2 == 1){
                //
                price += lakePrice;
                System.out.println("you have selected "+ roomChoice+ 
                " with a lake view for $"+ price);
            }else {
                System.out.println("You selected a park view. Total price: $" + (price+lakePrice));
            }
        }
        input.close();
    }
    //
}
