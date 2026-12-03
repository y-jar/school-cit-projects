//
import java.util.Scanner;
public class Percentages 
{
    //
    public static void main(String[] args)
    {
        //
        Scanner input = new Scanner(System.in);
        System.out.print("Enter the double >>");
        Double theDouble = input.nextDouble();
        System.out.print("Enter the other double >>");
        Double theOtherDouble = input.nextDouble();
        input.close();
        //------------
        computePercent(theDouble, theOtherDouble);
        computePercent(theOtherDouble, theDouble);
        //
    }
    public static void computePercent(double theDouble, double theOtherDouble)
    {
        //
        double percentage = (theDouble/theOtherDouble) * 100;
        System.out.println(theDouble + " is "+ percentage + " percent of "+ theOtherDouble);
        //
    }
    //
}
