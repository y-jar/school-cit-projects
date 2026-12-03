//
/*
Create a subclass named CustomTee that descends from TeeShirt and 
includes a field to hold the slogan requested for the shirt (slogan). 
Include get and set methods for this field.
*/
//
public class CustomTee extends TeeShirt {
    //
    String slogan;
    //set&get
    public void setSlogan(String var){this.slogan=var;}
    public String getSlogan(){return slogan;}
}
