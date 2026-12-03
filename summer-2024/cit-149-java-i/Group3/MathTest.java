//
/*
Write a Java application called MathTest that uses the Math class to 
determine the answers for each of the following and print them to the console:

    The square root of 37

    The sine and cosine of 300

    The value of the floor, ceiling, and round of 22.8

*/
//
public class MathTest {
    //
    public static void main(String[]args){
        //calc square root of 37
        double sqrt37 = Math.sqrt(37);
        System.out.println("the Square root of 37 is "+ sqrt37);
        //sine and cosine of 300
        double cos300 = Math.cos(300);
        double sin300 = Math.sin(300);
        System.out.println("The sine and cosine of 300 is"+ sin300+ " and "+ cos300);
        //floor, ceiling, and round of 22.8
        double floor22_8 = Math.floor(22.8);
        double ceil22_8 = Math.ceil(22.8);
        double round22_8 = Math.round(22.8);
        System.out.println("the floor of 22.8 is "+ floor22_8);
        System.out.println("the ceiling of 22.8 is "+ ceil22_8);
        System.out.println("22.8 rounded is "+ round22_8);

        //
    }
    //
}
