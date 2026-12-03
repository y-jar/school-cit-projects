//
/*
Write a program called CellPhoneService for Horizon Phones, 
a provider of cellular phone service.

Prompt a user for maximum monthly values for talk minutes 
needed, text messages needed, and gigabytes of data needed, 
and then display a recommendation for the best plan for the 
customer’s needs.

----A customer who needs fewer than 500 minutes of talk and 
     no text or data should buy Plan A at $49 per month.
----A customer who needs fewer than 500 minutes of talk and 
     any text messages should buy Plan B at $55 per month.
----A customer who needs 500 or more minutes of talk and no data 
     should buy either Plan C for up to but not including 100 text 
     messages at $61 per month or Plan D for 100 text messages or more at $70 per month.
----A customer who needs any data should buy Plan E for up to but 
     not including 3 gigabytes at $79 per month or Plan F for 3 gigabytes 
     or more at $87 per month.

An example of the program is shown below:

Enter talk minutes needed >> 525
Enter text messages needed >> 1000
Enter gigabytes of data needed >> 3
Plan F  $87 per month

*/
//
import java.util.Scanner;
public class CellPhoneService{
    //
    public static void main(String[]args){
        //
        int minutesNeeded;
        int messagesNeeded;
        int gigsNeeded;
        //
        Scanner input = new Scanner(System.in);
        System.out.print("Enter talk minutes needed >> ");
        minutesNeeded = input.nextInt();
        System.out.print("Enter text messages needed >> ");
        messagesNeeded = input.nextInt();
        System.out.print("Enter gigabytes of data needed >> ");
        gigsNeeded = input.nextInt();
        input.close();
        if (minutesNeeded< 500 && (messagesNeeded==0 || gigsNeeded==0)){
            //
            System.out.println("plan A at $49 per month");
        }
        if (minutesNeeded< 500 && messagesNeeded != 0){
            //
            System.out.println("plan B at $55 per month");
        }
        if (minutesNeeded>= 500 && gigsNeeded == 0){
            //
            if (messagesNeeded<100){
                //
                System.out.println("plan C at $61 per month");
            }else{
                //
                System.out.println("plan D at $70 per month");
            }
        }
        if (gigsNeeded<3){
            //
            System.out.println("plan E at $79 per month");
        }else{
            //
            System.out.println("plan F at $87 per month");
        }
        //
    }
    //
}