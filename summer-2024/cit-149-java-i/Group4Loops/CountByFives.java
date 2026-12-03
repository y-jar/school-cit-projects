//
/*
Write an application called CountByFives that includes final 
constants named START and STOP that are set to 5 and 500, respectively. 
The application counts by five from 5 through 500 inclusive, and it starts 
a new line after every multiple of 50 (50, 100, 150, and so on). 
*/
//
public class CountByFives{
    //
    public static void main(String[]args){
        //
        final int START = 5;
        final int STOP = 500;
        int holder = START;
        int incrementNumber = 5;
        while (holder >=START && holder <= STOP){
            //
            System.out.print(holder+" ");
            if (holder % 50 == 0){
                System.out.println();
            }
            holder+=incrementNumber;
            //
        }
        //
    }
    //
}