/*Create a class named BloodData that includes String fields that 
hold a blood type as bloodType (the four blood types are O, A, B, and AB) 
and an Rh factor as rhFactor (the factors are + and –).

Create a default constructor that sets the fields to O and + and an 
overloaded constructor that requires values for both fields.

Include get and set methods for each field.*/
public class BloodData {
    //blood Types
    String bloodType; //O, A, B, and AB
    String rhFactor;  // + or -
    //default constructor
    public BloodData(){
        //
        bloodType = "O";
        rhFactor = "+";
        //
    }
    //overloaded
    public BloodData(String bloodType, String rhFactor){
        //
        this.bloodType = bloodType;
        this.rhFactor = rhFactor;
        //
    }
    //getters and setters:
    public void setBloodType(String Type){this.bloodType = Type;}
    public void setRhFactor(String Factor){this.rhFactor = Factor;}
    public String getBloodType(){return bloodType;}
    public String getRhFactor(){return rhFactor;}
    //
}
