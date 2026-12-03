// Write your code here
public class MileConversions
{
    //
    public static void main(String[] args) 
    {
        final int INCHES_IN_MILE = 63360;
        final int FEET_IN_MILE = 5280;
        final int YARDS_IN_MILE = 1760;
        int miles = 14;
        //-------------
        float totalInches = INCHES_IN_MILE * miles; 
        float totalFeet = FEET_IN_MILE * miles;
        float totalYards = YARDS_IN_MILE * miles;
        System.out.print("total miles: " + miles + "miles, and there are " + totalYards + "yd, " + totalFeet + "ft, and " + totalInches + "in");
    }
}