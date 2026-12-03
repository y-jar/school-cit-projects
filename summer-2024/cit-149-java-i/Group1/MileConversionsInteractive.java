// Write your code here
import java.util.Scanner;
public class MileConversionsInteractive
{
    //
    public static void main(String[] args) 
    {
        final int INCHES_IN_MILE = 63360;
        final int FEET_IN_MILE = 5280;
        final int YARDS_IN_MILE = 1760;
        //user inputs miles
        Scanner input = new Scanner(System.in);
        System.out.print("type a # for miles convertion: ");
        int miles = input.nextInt();
        //-------------
        float totalInches = INCHES_IN_MILE * miles; 
        float totalFeet = FEET_IN_MILE * miles;
        float totalYards = YARDS_IN_MILE * miles;
        System.out.print("total miles: " + miles + "miles, and there are " + totalYards + "yd, " + totalFeet + "ft, and " + totalInches + "in");
        //end
        input.close();
    }
}