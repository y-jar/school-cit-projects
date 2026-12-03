//
public class Lease {
    //
    String name;
    int aptNumber;
    double rent; //monthly rent
    int term;
    //
    public void constructor(String name, int aptNumber, double rent, int term){
        //
        this.name = "XXX";
        this.aptNumber = 0;
        this.rent = 1000;
        this.term = 12;
        //
        this.name = name;
        this.aptNumber = aptNumber;
        this.rent = rent;
        this.term = term;
        //
    }
    //--------------------Set methods
    public void setName(String sentName){
        //
        name = sentName;
        //
    }
    public void setAptNumber(int sentAptNumber){
        //
        aptNumber = sentAptNumber;
        //
    }
    public void setRent(double sentRent){
        //
        rent = sentRent;
        //
    }
    public void setTerm(int sentTerm){
        //
        term = sentTerm;
        //
    }
    //----------------------Get methods
    public String getName(){
        //
        return name;
        //
    }
    public int getAptNumber(){
        //
        return aptNumber;
        //
    }
    public double getRent(){
        //
        return rent;
        //
    }
    public int getTerm(){
        //
        return term;
        //
    }
    //----------------------Pet methods
    public void addPetFee(){
        //
        rent += 10;
        explainPetPolicy();
        //
    }
    public static void explainPetPolicy(){
        //
        System.out.println("you will have $10 added to your rent due to the pet fee");
        //
    }
    //
}
