//
/*
Write an application called DemoTees that prompts a user 
for values to create two objects of each class, and demonstrates 
that all the methods work correctly.

An example of the program is shown below:

Enter order number >> 641
Enter color >> lime
Enter size >> MD
Enter order number >> 642
Enter color >> lime
Enter size >> XL
Enter order number >> 839
Enter color >> blue
Enter size >> XXL
Enter slogan for shirt >> H3LL0!
Enter order number >> 1014
Enter color >> pink
Enter size >> L
Enter slogan for shirt >> TTSC  
Order #641
     Description: MD lime
     Price: $19.99
Order #642
     Description: XL lime
     Price: $19.99
Order #839
     Description: XXL blue
     Price: $22.99
     Slogan: H3LL0!
Order #1014
     Description: L pink
     Price: $19.99
     Slogan: TTSC

*/
//
import java.util.Scanner;

public class DemoTees {
     //
     public static void main(String[]args){
          //objects
          Scanner input=new Scanner(System.in);
          TeeShirt teeOBJ1=new TeeShirt();
          TeeShirt teeOBJ2=new TeeShirt();
          CustomTee customTeeOBJ3=new CustomTee();
          CustomTee customTeeOBJ4=new CustomTee();

          //normal tee
          //obj1
          System.out.print("Enter order number >> ");
          teeOBJ1.setOrderNumber(input.nextInt());
          input.nextLine(); // Consume the newline character
          System.out.print("Enter color >> ");
          teeOBJ1.setColor(input.nextLine());
          System.out.print("Enter size >> ");
          teeOBJ1.setSize(input.nextLine());
          //obj2
          System.out.print("Enter order number >> ");
          teeOBJ2.setOrderNumber(input.nextInt());
          input.nextLine(); // Consume the newline character
          System.out.print("Enter color >> ");
          teeOBJ2.setColor(input.nextLine());
          System.out.print("Enter size >> ");
          teeOBJ2.setSize(input.nextLine());

          //customTee
          //obj3
          System.out.print("Enter order number >> ");
          customTeeOBJ3.setOrderNumber(input.nextInt());
          input.nextLine(); // Consume the newline character
          System.out.print("Enter color >> ");
          customTeeOBJ3.setColor(input.nextLine());
          System.out.print("Enter size >> ");
          customTeeOBJ3.setSize(input.nextLine());
          System.out.print("Enter slogan for shirt >> ");
          customTeeOBJ3.setSlogan(input.nextLine());
          //obj4
          System.out.print("Enter order number >> ");
          customTeeOBJ4.setOrderNumber(input.nextInt());
          input.nextLine(); // Consume the newline character
          System.out.print("Enter color >> ");
          customTeeOBJ4.setColor(input.nextLine());
          System.out.print("Enter size >> ");
          customTeeOBJ4.setSize(input.nextLine());
          System.out.print("Enter slogan for shirt >> ");
          customTeeOBJ4.setSlogan(input.nextLine());
          input.close();

          //display all data
          //obj1
          System.out.println("order #"+teeOBJ1.getOrderNumber()+"\n   Description: "+
          teeOBJ1.getSize()+" "+teeOBJ1.getColor()
          +"\n     Price: $"+teeOBJ1.getPrice());
          //obj2
          System.out.println("order #"+teeOBJ2.getOrderNumber()+"\n   Description: "+
          teeOBJ2.getSize()+" "+teeOBJ2.getColor()
          +"\n     Price: $"+teeOBJ2.getPrice());
          //obj3
          System.out.println("order #"+customTeeOBJ3.getOrderNumber()+"\n   Description: "+
          customTeeOBJ3.getSize()+" "+customTeeOBJ3.getColor()
          +"\n     Price: $"+customTeeOBJ3.getPrice()+"\n   Slogan: "+customTeeOBJ3.getSlogan());
          //obj4
          System.out.println("order #"+customTeeOBJ4.getOrderNumber()+"\n   Description: "+
          customTeeOBJ4.getSize()+" "+customTeeOBJ4.getColor()
          +"\n     Price: $"+customTeeOBJ4.getPrice()+"\n   Slogan: "+customTeeOBJ4.getSlogan());
          //
     }//end of:
}
