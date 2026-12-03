//
/*
Copy the code from your PastPresentFuture program into 
PastPresentFuture2. Use the Web to learn how to use the 
LocalDate Boolean methods isBefore(), isAfter(), and equals(). 
Use your knowledge to write a program that prompts a user for a 
month, day, and year, and then displays a message specifying whether 
the entered day is in the past, the current date, or in the future.
*/
//
import java.time.LocalDate;
import java.util.Scanner;

public class PastPresentFuture2 {
    //
    public static void main(String[]args){
        //
        int inputMonth;
        int inputDay;
        int inputYear;
        //
        Scanner input =new Scanner(System.in);
        LocalDate currentDate = LocalDate.now();
        System.out.print(currentDate);
        //
        System.out.print("Enter a month >> ");
        inputMonth = input.nextInt();
        System.out.print("Enter a day >> ");
        inputDay = input.nextInt();
        System.out.print("Enter a year (four digits) >> ");
        inputYear = input.nextInt();
        input.close();
        LocalDate enteredDate = LocalDate.of(inputMonth, inputDay,inputYear);

        //display da IF's
        //int currentYear = currentDate.getYear();
        //int currentMonth = currentDate.getMonthValue();
        //int currentDay = currentDate.getDayOfMonth();

        if (enteredDate.isBefore(currentDate)){
            //
            System.out.println("this is the past");
        }
        if(enteredDate.equals(currentDate)){
            //
            System.out.println("this is today");
        }
        if(enteredDate.isAfter(currentDate)){
            //
            System.out.println("this is the FUTURE");
        }
        //
    }
    //
}
