//
/*
Write an application called DemoHorses that prompts the 
user for appropriate field values and demonstrates using 
objects of each class, Horse and RaceHorse.

An example of the program is shown below:

Enter name for horse >> Dexter
Enter color for Dexter >> Roan
Enter year of birth >> 2000
Enter name for race horse >> Zenyatta
Enter color for Zenyatta >> Dark Bay
Enter year of birth >> 2004
Enter number of races for Zenyatta >> 20
Dexter is Roan and was born in 2000.
Zenyatta is Dark Bay and was born in 2004.
Zenyatta has been in 20 races.

*/
//

import java.util.Scanner;

public class DemoHorses {
    //
    public static void main(String[]args){
        //
        Scanner input=new Scanner(System.in);
        
        //horse 1 regular without racing
        Horse horse1=new Horse();
        System.out.print("Enter name for horse >> ");
        horse1.setName(input.nextLine());
//
        System.out.print("Enter color for "+horse1.getName()+" >> ");
        horse1.setColor(input.nextLine());
//
        System.out.print("Enter year of birth >> ");
        horse1.setBirthYear(input.nextInt());
        input.nextLine(); // Consume newline


        //horse 2 race horse
        RaceHorse horseRace=new RaceHorse();
        System.out.print("Enter name for race horse >> ");
        horseRace.setName(input.nextLine());
//
        System.out.print("Enter color for "+horseRace.getName()+" >> ");
        horseRace.setColor(input.nextLine());
//
        System.out.print("Enter year of birth >> ");
        horseRace.setBirthYear(input.nextInt());
//
        System.out.print("Enter number of races for "+horseRace.getName()+" >> ");
        horseRace.setRaces(input.nextInt());

        input.close();//der wortwort is closed :3

        // display info
        System.out.println(horse1.getName()+" is "+ horse1.getColor()+" and was born in "+horse1.getBirthYear()+".");
        System.out.println(horseRace.getName()+" is "+ horseRace.getColor()+" and was born in "+horseRace.getBirthYear()+".");
        System.out.println(horseRace.getName()+" has been in "+horseRace.getRaces()+" races.");

    }//end of:
    
    
    

}
