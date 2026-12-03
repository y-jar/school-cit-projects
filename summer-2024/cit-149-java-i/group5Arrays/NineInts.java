//
/*
Write an application called NineInts that stores 
nine integers in an array named numbers. Display the 
integers from first to last, and then display the integers 
from last to first.

An example of the program is shown below:

10  15  19  23  26  29  31  34  38  
38  34  31  29  26  23  19  15  10 

info> When testing your program use the integers listed in the example above.
*/
//

public class NineInts {
    //
    private static final int FIRST=10;
    private static final int SECOND=15;
    private static final int THIRD=19;
    private static final int FOURTH=23;
    private static final int FIFTH=26;
    private static final int SIXTH=29;
    private static final int SEVENTH=31;
    private static final int EIGHTH=34;
    private static final int NINTH=38;

    public static void main(String[]args){
        int[] numbers={FIRST,SECOND,THIRD,FOURTH,FIFTH,SIXTH,SEVENTH,EIGHTH,NINTH}; //declaires an array
        

        // Display the integers from first to last
         
        for(int eleMent=0;eleMent<numbers.length;eleMent++){
            //
            System.out.print(numbers[eleMent]+" ");
        }

        System.out.println();

        // Display the integers from last to first
        
        for(int eleMent=numbers.length-1;eleMent>=0;eleMent--){
            //
            System.out.print(numbers[eleMent]+" ");
        }
    }
    //
}
