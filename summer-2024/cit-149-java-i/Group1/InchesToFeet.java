// Write your code here
public class InchesToFeet
{
    //
    public static void main(String[] args)
    {
        //
        final int INCHES_IN_FOOT = 12;
        int inches = 86;
        //--------------
        float totalFeet = inches / INCHES_IN_FOOT;
        float remainingInches = inches / INCHES_IN_FOOT;
        System.out.print(inches + " inche(s) is " + totalFeet + " feet and " + remainingInches + " inches");
        //
    }
    //
}