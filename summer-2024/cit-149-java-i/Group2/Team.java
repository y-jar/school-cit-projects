/*
Create a class to hold data about a high school sports team. 
The Team class holds data fields for high school name as school 
(such as Roosevelt High), sport as sport (such as Basketball), 
and team name as mascot (such as Dolphins). Also include a public 
final static String named MOTTO and initialize it to Sportsmanship!.

Include a default constructor that takes no parameters. Then, include 
an overloaded constructor that takes parameters for each data field.

Include get methods that return the values of the data fields.
*/
//

public class Team {
    //
    private String school; //school name
    private String sport; // sport name
    private String mascot; // teamname
    public final String MOTTO = "Sportsmanship!";
    public Team(){
        this.school ="";
        this.sport = "";
        this.mascot = "";
        //
    }
    public Team(String school,String sport,String mascot){
        this.school=school;
        this.sport=sport;
        this.mascot=mascot;
        //
    }
    //
    public String getSchool(){return school;}
    public String getSport(){return sport;}
    public String getMascot(){return mascot;}
    public String getMOTTO(){return MOTTO;}
    //
}
