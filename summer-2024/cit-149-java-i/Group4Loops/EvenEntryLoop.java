//
/*
Write an application called EvenEntryLoop that asks a user 
to type an even number or the sentinel value 999 to stop. When the 
user types an even number, display the message Good job! and 
then ask for another input. When the user types an odd number, 
display an error message and then ask for another input. When the 
user types the sentinel value 999, end the program.

An example of the program is shown below:

Enter an even number or 999 to quit >> 12
Good job!
Enter an even number or 999 to quit >> 20
Good job!
Enter an even number or 999 to quit >> 23
23 is not an even number
Enter an even number or 999 to quit >> 999

*/
//Tasks: Create the EvenEntryLoop class.
//Tasks: The EvenEntryLoop program accepts multiple input values and determines 
//  if they are even or odd.
//
import java.util.Scanner;
public class EvenEntryLoop {
    //
    public static void main(String[]args){
        //
        final int WORTWORT_END = 999;
        int holderValue = 2;
        Scanner input= new Scanner(System.in);
        //
        while(holderValue !=WORTWORT_END){
            //
            System.out.print("Enter an even number or "+WORTWORT_END+" to quit >> ");
            holderValue = input.nextInt();
            if(holderValue%2==0){
                //
                System.out.print("Good job!");
            }else if(holderValue==WORTWORT_END){break;
            }else{
                //
                System.out.println(holderValue+" is not an even number");
            }
        }

        input.close();
        //
    }
    //
}
