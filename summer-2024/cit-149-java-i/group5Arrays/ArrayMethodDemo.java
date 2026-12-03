//
/*
Create an application called ArrayMethodDemo that prompts a user for 10 
integers and stores them in an array.

The application should call the five methods listed below:

info> Each of the five methods should be void, they should not return any values.

    (1) display(int[]) - display all the integers

    (2) displayReverse(int[]) - display all the integers in reverse order

    (3) displaySum(int[]) - display the sum of the integers

    (4) displayLessThan(int[], int) - display all values less than 12 or a 
    message if none are less than 12

    (5) displayHigherThanAverage(int[]) - display all values that are higher 
    than the calculated average value

An example of the program is shown below:

Enter integer #1 >> 3
Enter integer #2 >> 34
Enter integer #3 >> 47
Enter integer #4 >> 3
Enter integer #5 >> 44
Enter integer #6 >> 27
Enter integer #7 >> 32
Enter integer #8 >> 34
Enter integer #9 >> 26
Enter integer #10 >> 29
The numbers are  3  34  47  3  44  27  32  34  26  29  
The numbers in reverse order are  29  26  34  32  27  44  3  47  34  3 
The sum of all numbers is 279
3 3 are less than the limit 12
The average is 27.9
34  47  44  32  34  29  are greater than the average

*/
//tasks:
//Task 02: The display() method displays the array values first to last.
//Task 03: The displayReverse() method displays the array from last to first.
//Task 04: The displaySum() method displays the sum of all the numbers in the array.
//Task 05: The displayLessThan() method displays the numbers in the array less than 
//the limit value.
//

import java.util.Scanner;

public class ArrayMethodDemo {
    //
    public static void main(String[]args){
        //
        final int AMMOUNT_OF_ELEMENTS=10;
        int[] numbers=new int[AMMOUNT_OF_ELEMENTS];
        Scanner input =new Scanner(System.in);

        //ask user for input 10 times & assign values to list
        for(int counter=0; counter<numbers.length;counter++){
            //
            System.out.print("Enter integer #"+(counter+1)+" >> ");
            numbers[counter]=input.nextInt();; //set usr input to the slot it is suposed to be in
        }
        input.close();
        //call da metoads
        display(numbers);
        displayReverse( numbers);
        displaySum(numbers);
        displayLessThan(numbers,12);
        displayHigherThanAverage(numbers);
        
    }//end of main... wortwort

    //task 2: Display the array values from first to last
    public static void display(int[]numbers){
        //
        System.out.print("the numbers are ");
        for(int num:numbers){//display the array using the ':'
            //
            System.out.print(num+ " ");
        }
        System.out.println();
    }//end of display

    //Task 3: Display the array values in reverse order
    public static void displayReverse(int[] numbers){
        //
        System.out.print("The numbers in reverse order are  ");
        for(int i=numbers.length-1;i>=0;i--){
            System.out.print(numbers[i]+" ");
        }
        System.out.println();
    }//end of displayReverse

    // Task 04: Display the sum of all numbers in the array
    public static void displaySum(int[] numbers){
        //
        int Sum=0;
        for(int num:numbers){
            Sum+=num;//add to total
        }
        System.out.println("The sum of all numbers is "+Sum);
    }//end of displaySum

    // Task 05: Display numbers less than the specified limit
    public static void displayLessThan(int[] numbers, int limit){
        //
        boolean noLessThan=true;
        for(int valueHold:numbers){
            if(valueHold<limit){
                System.out.print(valueHold);
                noLessThan=false;//if it be based it shall pass!
            }
        }
        if(noLessThan==true){
            System.out.print("there are no values under "+limit);
        }else{System.out.print(" are less than the limit "+limit);}
        System.out.println();
    }//end of displayLessThan

    // Task 06: Display numbers greater than the average
    public static void displayHigherThanAverage(int[] numbers){
        //
        double average = calculateAverage(numbers);
        System.out.print("The average is: "+ average); //%.2f
        System.out.println();

        //find and print the values that are greater than average
        for(int valueHold:numbers){
            if(valueHold>average){
                System.out.print(valueHold+" ");
            }
        }
        System.out.println(" are greater than the average");
    }//end of displayHigherThanAverage

    //calculate the average
    public static double calculateAverage(int[] numbers) {
        int sum = 0;
        for (int num : numbers) {
            sum += num;
        }
        return (double) sum / numbers.length;
    }//end of calculateAverage
    //
}
