//
/*
Write an application called PastPresentFuture that uses the 
LocalDate class to access the current date.

Prompt a user for a month, day, and year. 
Display a message that specifies whether the entered date is:
 (1) not this year,
 (2) in an earlier month this year, 
 (3) in a later month this year, 
 or (4) this month.

An example of the program is shown below:

Enter a month >> 7
Enter a day >> 20
Enter a year (four digits) >> 2021
7 is this month
*/
//  = input.nextInt();
import java.util.Scanner;
import java.time.LocalDate;
public class PastPresentFuture{
    //
    public static void main(String[]args){
        //
        int inputMonth;
        //int inputDay;
        int inputYear;
        //
        Scanner input =new Scanner(System.in);
        LocalDate currentDate = LocalDate.now();
        System.out.print(currentDate);
        //
        System.out.print("Enter a month >> ");
        inputMonth = input.nextInt();
        System.out.print("Enter a day >> ");
        //inputDay = input.nextInt();
        System.out.print("Enter a year (four digits) >> ");
        inputYear = input.nextInt();
        input.close();

        //display da IF's
        int currentYear = currentDate.getYear();
        int currentMonth = currentDate.getMonthValue();
        //int currentDay = currentDate.getDayOfMonth();

        if (inputYear != currentYear){
            //
            System.out.println(inputYear+ " is not this year");
        }
        if(currentMonth>inputMonth){
            //
            System.out.println(inputMonth+ " is an earlier month this year");
        }
        if(currentMonth<inputMonth){
            //
            System.out.println(inputMonth+ " is a later month this year");
        }
        if(currentMonth==inputMonth){
            //
            System.out.println(inputMonth+ " is this month");
        }
        //
    }
    //
}