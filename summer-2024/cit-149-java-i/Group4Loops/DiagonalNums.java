//
/*
Write an application called DiagonalNums that prompts the user for a 
single-digit integer and uses a loop to create the pattern shown in the 
example below. In the example, the user entered a 3, and 10 lines are 
displayed; each 3 appears one additional space to the right.

An example of the program is shown below:

Enter a single digit >> 3
3
 3
  3
   3
    3
     3
      3
       3
        3
         3

*/
//
import java.util.Scanner;
public class DiagonalNums {
    //
    public static void main(String[]args){
        //
        Scanner input=new Scanner(System.in);
        System.out.print("Enter a single digit >> ");
        int singleDigit=input.nextInt();
        input.close();

        //
        for(int holder=1;holder<=10; holder++){
            //
            for(int spaces=1; spaces<holder; spaces++){
                //
                System.out.print(" ");
            }
            System.out.println(singleDigit);
        }
        //
    }
    //
}
