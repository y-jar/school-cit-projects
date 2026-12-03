//
/*
Create a subclass of Horse named RaceHorse, which contains an 
additional field that holds the number of races (races) in which 
the Horse has competed and additional methods to get and set the new field.
*/
//
public class RaceHorse extends Horse {//this is the host of the RaceHorse subclass
    //
    public int races;//addition feild for der race

    //getter
    public int getRaces(){return this.races;}

    //setter
    public void setRaces(int racesSent){this.races=racesSent;}
}
