//
/*
Write an application named TestGame to instantiate a Game object, 
prompt the user for the Game details, then pass the Game to a method 
that displays the details about the Game.

An example of the program is shown below:

The game between My High School Soccer Eagles
   and Your High School Soccer Falcons
   takes place at 6:45PM

*/
//
import java.util.Scanner;
public class TestGame {
    //
    public static void main(String[] args){
        //
        Scanner input = new Scanner(System.in);
        //prompt user for game stuff
        System.out.print("enter the first team name");
        String team1Name = input.nextLine();

        System.out.print("enter the second team name");
        String team2Name = input.nextLine();

        System.out.print("Enter the game time(like 7:45PM)");
        String gameTime = input.nextLine();
        input.close();
        //create team objects :(
        Team team1 = new Team(team1Name, "Soccer", "eagles");
        Team team2 = new Team(team2Name, "Soccer", "eagles");
        //game obj
        Game game = new Game(team1, team2, gameTime);
        //display
        System.out.println("The game between "+ team1.getSchool()+ " "+ team1.getMascot()+ " and "+ team2.getSchool()+ " "+ team2.getMascot()+ " takes place at "+ game.getTime());
        //
    }
    //
}
