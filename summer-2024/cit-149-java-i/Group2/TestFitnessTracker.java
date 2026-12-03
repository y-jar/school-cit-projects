//
/* 
Create an application that instantiates two FitnessTracker objects. 
Prompt the user for values for one object, and pass those values to the 
three constructor parameters. Retain the default constructor values for 
the other object. Display the values for each object.

An example of the program is shown below:

Enter activity >> swimming
Enter minutes spent swimming >> 90
Enter month >> 2
Enter day >> 24
Enter year >> 2021
Activity log:
swimming 90 minutes on 2021-02-24
running 0 minutes on 2021-01-01

*/
import java.time.LocalDate;
import java.util.Scanner;
public class TestFitnessTracker {
    //
    public static void main(String[] args){
        //
        String activity;
        int minutes;
        int month;
        int day;
        int year;
        //objects
        Scanner input = new Scanner(System.in);
        FitnessTracker object2 = new FitnessTracker();
        //FitnessTracker object2 = new FitnessTracker();
        //---------------------------------------get user imput
        System.out.print("Enter activity >>> ");
        activity = input.nextLine();
        System.out.print("Enter minutes spent "+ activity+ " >>> ");
        minutes = input.nextInt();
        System.out.print("Enter Month number >>>");
        month = input.nextInt();
        System.out.print("Enter day >>> ");
        day = input.nextInt();
        System.out.print("Enter year >>> ");
        year = input.nextInt();
        input.close();
        
        //objects
        LocalDate customDate = LocalDate.of(year,month,day); //use custom date to put in the object
        FitnessTracker object1 = new FitnessTracker(activity, minutes, customDate);
        //------------------------------------Output
        System.out.println("Activity log:");
        System.out.println(object1.getActivity()+ " "+ object1.getMinutes()+ " minutes on "+ object1.getDate());
        System.out.println(object2.getActivity()+ " "+ object2.getMinutes()+ " minutes on "+ object2.getDate());
        object1.DaPrinter();
        object2.DaPrinter();
        //
    }
    //
}
