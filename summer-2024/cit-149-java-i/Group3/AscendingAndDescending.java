/*
Write an application called AscendingAndDescending that 
asks a user to enter three integers. Display them in ascending 
and descending order.

An example of the program is shown below:

Enter an integer... 1
And another... 2
And just one more... 3
Ascending: 1 2 3
Descending: 3 2 1

*/
import java.util.Scanner;
import java.util.Arrays;
public class AscendingAndDescending {
    //
    public static void main(String[] args){
        //
        Scanner input = new Scanner(System.in);

        System.out.print("Enter an integer... ");
        int num1 = input.nextInt();
        System.out.print("And another... ");
        int num2 = input.nextInt();
        System.out.print("And just one more... ");
        int num3 = input.nextInt();
        input.close();

        //make mine array :3
        int[] inputedNumbers = {num1,num2,num3};

        Arrays.sort(inputedNumbers);

        //do da displayin'
        System.out.print("Ascending: ");
        for (int i : inputedNumbers){
            //
            System.out.print(i +" ");
        }

        //display da Decending uno
        System.out.print("\nDescending: ");
        for (int i = inputedNumbers.length -1; i >= 0; i--){
            //
            System.out.print(inputedNumbers[i] + " ");
        }
        //
    }
    //
}
