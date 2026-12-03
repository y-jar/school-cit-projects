//
/*
Create a class named Candle for a candle-making business. 
Include data fields for color (color), height (height), and price (price). 
Create get methods for all three fields. Create set methods 
for color and height, but not for price. Instead, when height is set, 
determine the price as $2 per inch.
*/
//
public class Candle {
    //
    public String color;
    public int height;//in inches?
    public double price;

    //set
    public void setColor(String color){this.color=color;}
    public void setHeight(int height){this.height=height;
        this.price=height*2;
    }//2$ per inch

    //get
    public String getColor(){return color;}
    public int getHeight(){return height;}
    public double getPrice(){return price;}
}