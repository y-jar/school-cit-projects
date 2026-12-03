//
/*
Write an application called ShadyRestRoom for the Shady 
Rest Hotel; the program determines the price of a room. 
Ask the user to choose 1 for a queen bed, 2 for a king, 
or 3 for a king and a pullout couch. The output echoes the 
input and displays the price of the room: $125 for queen, 
$139 for king, and $165 for a suite with a king bed and a 
pullout couch. If the user enters an invalid code, display 
an appropriate message and set the price to 0.

An example of the program is shown below:

Menu

(1) Queen bed
(2) King bed
(3) Suite with a king bed and pull-out couch
Enter Selection (1, 2, or 3) >> 2
You selected King bed  $139

*/
//
import java.util.Scanner;
public class ShadyRestRoom {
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
        input.close();
        //Switch 
        double price = 0.0;
        double queenPrice = 125.0;
        double kingPrice = 139.0;
        double suitePrice = 165.0;
        switch (userChoice){
            //
            case 1:
            price = queenPrice;
            System.out.println("You selected the queen bed $"+ price);
            break;
            case 2:
            price = kingPrice;
            System.out.println("You selected the king bed $"+ price);
            break;
            case 3:
            price = suitePrice;
            System.out.println("You selected the suite $"+ price);
            break;
            default:
            price = 0.0;
            System.out.println("Invalid choice, the price is now set to $"+ price);
        }
    }
    //
}
