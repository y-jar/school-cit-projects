//
/*
Write an application named BadSubscriptCaught in which you 
declare an array of eight first names. Write a try block in 
which you prompt the user for an integer and display the name 
in the requested position. Create a catch block that catches the 
potential ArrayIndexOutOfBoundsException thrown when the user enters 
a number that is out of range. The catch block also should display an error message.

Examples of the program are shown below:

Enter a number, and I will display a name >> 
5
Name is Fred

Enter a number, and I will display a name >> 
10
Subscript out of range.

*/
//

import java.util.Scanner;

public class BadSubscriptCaught{
    //
    public static void main(String[]args){
        //
        final String[] namesArray={"Adam", "Jacob", "Tom", "Michael","Jacob", "Andrew", "William", "Joseph"};

        //Try block()
        try{
            //
            Scanner input=new Scanner(System.in);
            System.out.print("Enter a number, and I will display a name >> ");
            int positionOfNameChoice=input.nextInt();
            input.nextLine();//consume new line due to nextInt
            input.close();
            //if subscript is not out of range print name, otherwise: send to catch
            if(positionOfNameChoice>=1&&positionOfNameChoice<=namesArray.length){
                //
                System.out.println("Name is "+namesArray[positionOfNameChoice-1]);
            }
        }catch(ArrayIndexOutOfBoundsException exeptionHolder){
            //
            System.out.println("Subscript out of range.");
        }
    }//end of:
    //
}