//
/*
Create a class named Poem that contains fields for the title 
(title) of the Poem and the number of lines (lines) in it. Include a 
blank default constructor and a constructor that requires values for 
both fields. Also include get methods to retrieve field values.
*/
//
public class Poem {
    //
    public String title;
    public int lines;

    //blank const
    public Poem(){
        //
    }
    //constructor with values?
    public Poem(String title,int lines){
        //
        this.title=title;
        this.lines=lines;
    }
    //getters&setters
    public String getTitle(){return title;}
    public int getLines(){return lines;}
}
