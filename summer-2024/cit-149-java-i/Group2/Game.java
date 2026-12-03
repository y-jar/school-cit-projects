//
/*
Create a class named Game. Include two Team fields that hold 
data about the teams participating in the game, call them team1 
and team2. Also include a String field for game time as time (for example, 7 PM).

Include a default constructor that takes no parameters and 
an overloaded constructor that takes parameters for two Team 
objects and a time.

Add a get method for each data field in the Game class.
*/
//
public class Game {
    //
    private Team team1 = null;
    private Team team2 = null;
    private String time; //game time(eg "7 PM")
    //default
    public Game(){
        //
        this.team1 = null;
        this.team2 = null;
        this.time = "";
        //
    }
    //overloaded
    public Game(Team team1, Team team2, String time){
        //
        this.team1 = team1;
        this.team2 = team2;
        this.time = time;
        //
    }
    public Team getTeam1() {
        return team1;
    }

    public Team getTeam2() {
        return team2;
    }

    public String getTime() {
        return time;
    }
    //
}
