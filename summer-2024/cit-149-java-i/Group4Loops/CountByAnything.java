//
/*
Copy contents of the CountByFives application into the
 CountByAnything.java file and modify it so that the user 
 enters the value to count by. Start each new line after 10 
 values have been displayed. Rename the class to CountByAnything.

An example of the program is shown below:

Enter number to count by >> 7
7  14  21  28  35  42  49  56  63  70  
77  84  91  98  105  112  119  126  133  140  
147  154  161  168  175  182  189  196  203  210  
217  224  231  238  245  252  259  266  273  280  
287  294  301  308  315  322  329  336  343  350  
357  364  371  378  385  392  399  406  413  420  
427  434  441  448  455  462  469  476  483  490  
497

*/
//
import java.util.Scanner;
public class CountByAnything {
    //
    public static void main(String[]args){
        //
        final int START = 5;
        final int STOP = 500;
        int holder = START;
        int incrementNumber = 5;
        //
        Scanner input = new Scanner(System.in);
        System.out.print("Enter number to cound by >> ");
        incrementNumber = input.nextInt();
        holder =incrementNumber;
        input.close();
        //
        while (holder >=START && holder <= STOP){
            //
            System.out.print(holder+" ");
            if (holder % 10 == 0){
                System.out.println();
            }
            holder+=incrementNumber;
            //
        }
        //
    }
    //
}
