//
/*
Create a TeeShirt class for Tamjeed’s Tee Shirt Company. 
Fields include an order number (orderNumber), size (size), color (color), and price (price). 
Create set methods for the order number, size, and color, and create get methods 
for all four fields. 
The price is determined by the size:

    $22.99 for XXL or XXXL
    $19.99 for all other sizes

*/
//
public class TeeShirt {
    //
    int orderNumber;
    String size;
    String color;
    double price=0.00;

    //set
    public void setOrderNumber(int number){this.orderNumber=number;}
    public void setSize(String size){
        this.size=size;
        if(size.equals("XXL") ||size.equals("XXXL")){
            this.price=22.99;
        }else{this.price=19.99;}
    }
    public void setColor(String color){this.color=color;}

    //get
    public int getOrderNumber(){return orderNumber;}
    public String getSize(){return size;}
    public String getColor(){return color;}
    public Double getPrice(){return price;}
}
