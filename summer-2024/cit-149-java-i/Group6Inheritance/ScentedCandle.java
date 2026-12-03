//
/*
Create a child class named ScentedCandle that contains an 
additional data field named scent and methods to get and set it. 
In the child class, override the parent’s method that sets the height 
to set the price of a ScentedCandle object at $3 per inch.
*/
//
public class ScentedCandle extends Candle {
    //
    public String scent;

    //get&set
    public void setScent(String wortSent){this.scent=wortSent;}
    @Override
    public void setHeight(int height){this.height=height;this.price = height * 3;}//3$ per inch
    public String getScent(){return scent;}
}
