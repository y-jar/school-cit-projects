//
public class Sandwich {
    //
    String mainIngredient = "";
    String bread = "";
    double price = 0;
    //------------------------------set
    public void setMainIngredient(String sentIngredient){
        //
        mainIngredient = sentIngredient;
        //
    }
    public void setBread(String sentBreadType){
        //
        bread = sentBreadType;
        //
    }
    public void setPrice(double sentPrice){
        //
        price = sentPrice;
        //
    }
    //------------------------------get results
    public String getMainIngredient(){
        //
        return mainIngredient;
        //
    }
    public String getBread(){
        //
        return bread;
        //
    }
    public Double getPrice(){
        //
        return price;
        //
    }
    //
}
