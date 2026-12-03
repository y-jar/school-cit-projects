/*
Create a class named Patient that includes an ID number (id), age (age), 
and BloodData (bloodData).

Provide a default constructor that sets the ID number to 0, the age to 
0, and the BloodData values to the default BloodData values (O and +). 
Create an overloaded constructor that provides values for each field.

Provide get methods for each field.
*/
public class Patient {
    //
    int id;
    int age;
    String bloodData;
    //default
    public Patient(){
        //
        this.id = 0;
        this.age = 0;
        this.bloodData = "O+";
    //
    }
    //overloaded
    public Patient(int id, int age, String bloodData){
        //
        this.id = id;
        this.age = age;
        this.bloodData = bloodData;
        //
    }
    //get and set
    public void setId(int id){this.id = id;}
    public void setAge(int age){this.age = age;}
    public void setBloodData(String bloodData){this.bloodData = bloodData;}
    public int getId(){return this.id;}
    public int getAge(){return this.age;}
    public String getBloodData(){return this.bloodData;}
    //
}
