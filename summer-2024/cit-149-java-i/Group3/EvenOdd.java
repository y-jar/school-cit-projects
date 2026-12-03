//
/*
Write an application called EvenOdd that asks a user to enter an integer. 
Pass the integer to a method called isEven that determines whether the number 
is even and returns a Boolean value. Display a statement that indicates whether 
the integer is even or odd.

An example of the program is shown below:

Enter a number >> 122
122 is even

*/
//
import java.util.Scanner;
public class EvenOdd {
    //
    public static void main(String[]args){
        //
        Scanner inputValue = new Scanner(System.in);
        //
        System.out.print("Enter a Number >> ");
        int numValue = inputValue.nextInt();
        inputValue.close();
        //
        String evenOddResult = isEven(numValue);
        System.out.println(numValue+ " is "+ evenOddResult);
        //
    }
    public static String isEven(int numValue){
        //
        String valueResult = "odd";
        if (numValue % 2 == 0){
            //
            valueResult = "even";
        }
        //
        return valueResult;
        //
    }
    //
}
