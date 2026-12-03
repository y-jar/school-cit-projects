/*
Create an application called TestPatient that declares 
three Patient objects. Use all default values for one 
Patient object, prompt the user for values for the second 
Patient object, and for the third object, prompt the user 
for Patient data but use default values for that Patient’s BloodData.

An example of the program is shown below:

Enter ID number for patient >> 13
Enter age for patient 13 >> 23
Enter blood type for patient 13 >> AB
Enter RH factor for patient 13 >> -
Enter ID number for second patient >> 99
Enter age for patient 99 >> 12
Patient #0  age: 0
   The blood is type O+
Patient #13  age: 23
   The blood is type AB-
Patient #99  age: 12
   The blood is type O+
*/
import java.util.Scanner;
public class TestPatient {
    //
    public static void main(String[]args){
        //
        //locals
        int inputId;
        int inputAge;
        String inputBloodType;
        String inputRhFactor;
        //objects
        Scanner input = new Scanner(System.in);
        Patient Patient1 = new Patient();
        //-------------------------------user input with full object 2
        System.out.print("Enter ID number for patient >> ");
        inputId = input.nextInt();
        System.out.print("Enter age for patient "+ inputId + " >> ");
        inputAge = input.nextInt();
        input.nextLine();
        System.out.print("Enter Blood Type for patient "+ inputId+ " >> ");
        inputBloodType = input.nextLine();
        System.out.print("Enter RH factor for patient "+ inputId+ " >> ");
        inputRhFactor = input.nextLine();
        Patient Patient2 = new Patient(inputId, inputAge, inputBloodType);
        //user input with full object 3 exept use default blood data
        System.out.print("Enter ID number for patient >> ");
        inputId = input.nextInt();
        System.out.print("Enter age for patient "+ inputId + " >> ");
        inputAge = input.nextInt();
        input.close();
        Patient Patient3 = new Patient(inputId, inputAge,Patient1.getBloodData());
        //output patient 1
        System.out.println("patient #"+ Patient1.getId()+ " age: "+ Patient1.getAge());
        System.out.println("    The blood is type "+ Patient1.getBloodData());
        //------------------------------------------------------------
        //output patient 2
        System.out.println("patient #"+ Patient2.getId()+ " age: "+ Patient2.getAge());
        System.out.println("    The blood is type "+ Patient2.getBloodData()+inputRhFactor);
        //-----------------------------------------------------------------------------
        //print patient 3
        System.out.println("patient #"+ Patient3.getId()+ " age: "+ Patient3.getAge());
        System.out.println("    The blood is type "+ Patient3.getBloodData());
        //------------------------------------------------------------
        //
    }
}
