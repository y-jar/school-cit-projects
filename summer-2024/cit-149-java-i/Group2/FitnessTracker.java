/*Create a FitnessTracker class that includes three data fields for a fitness 
activity: a String for the name of the activity as activity, an int for the 
number of minutes spent participating as minutes, and a LocalDate for the date 
as date.

Create a default constructor that automatically sets the activity to running, 
the minutes to 0, and the date to January 1 of the current year. Overload 
the constructor so it receives parameters for each of the fields and assigns 
them appropriately.

Includes methods to get each data field. 
*/
import java.time.LocalDate;
public class FitnessTracker {
    //
    String activity;
    int minutes;
    LocalDate date;
    //* */
    //----------------------Default constructor
    public FitnessTracker(){
        //
        this.activity = "running";
        this.minutes = 0;
        this.date = LocalDate.of(LocalDate.now().getYear(), 1, 1);
        //
    }
    //----------------------overloaded constructor
    public FitnessTracker(String activity, int minutes, LocalDate date){
        //
        this.activity = activity;
        this.minutes = minutes;
        this.date = date;
        //
    }
    //
    public String getActivity(){
        //
        return activity;
        //
    }
    public int getMinutes(){
        //
        return minutes;
        //
    }
    public LocalDate getDate(){
        //
        return date;
        //
    }
    //
    public void DaPrinter(){
        //
        System.out.print(date);
        //
    }
    //
}
