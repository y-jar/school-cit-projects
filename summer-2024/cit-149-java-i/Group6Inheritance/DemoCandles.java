//
/*
Write an application called DemoCandles that instantiates a 
Candle object and a ScentedCandle object. Prompt the user for 
values for each object. For the ScentedCandle, offer the user at 
least four choices for the scent, such as gardenia, but you do not 
need to verify that the user enters one of the four choices. Display 
the details for each Candle.

An example of the program is shown below:

Enter a color for the candle >> purple
Enter a height in a whole number of inches >> 5
Enter a color for the scented candle >> orange
Enter a height in a whole number of inches >> 5
Enter a scent. Choose from the following:
gardenia, beach, pine, carnation     >> citrus
The 5 inch purple candle costs $10.0
The 5 inch citrus orange candle costs $15.0

*/
//

import java.util.Scanner;

public class DemoCandles {
    //
    public static String[] optionsArray={"gardenia, ","beach, ","pine, ","carnation "};
    public static void main(String[]args){
        //
        
        //objects
        Scanner input=new Scanner(System.in);
        Candle candleOBJ1=new Candle();
        ScentedCandle candleOBJ2=new ScentedCandle();

        //Candle object
        System.out.print("Enter a color for the candle >> ");
        candleOBJ1.setColor(input.nextLine());
        System.out.print("Enter a height in a whole number of inches >> ");
        candleOBJ1.setHeight(input.nextInt());
        input.nextLine();

        //ScentedCandle object
        System.out.print("Enter a color for the scented candle >> ");
        candleOBJ2.setColor(input.nextLine());
        System.out.print("Enter a height in a whole number of inches >> ");
        candleOBJ2.setHeight(input.nextInt());
        input.nextLine();
        System.out.print("Enter a scent. Choose from the following:\n");
        System.out.print(optionsArray[0]+optionsArray[1]+optionsArray[2]+optionsArray[3]+" >> ");
        candleOBJ2.setScent(input.nextLine());
        input.close();

        //print results
        System.out.println("the "+candleOBJ1.getHeight()+" inch "+candleOBJ1.getColor()+" candle costs $"+candleOBJ1.getPrice());
        System.out.println("the "+candleOBJ2.getHeight()+" inch "+candleOBJ2.getScent()+" "+candleOBJ2.getColor()+" candle costs $"+candleOBJ2.getPrice());
    }//end of:
}
