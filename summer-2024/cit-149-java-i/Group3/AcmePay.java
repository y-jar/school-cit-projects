//
/*
Create the AcmePay program for Acme Parts, which runs a small factory 
and employs workers who are paid one of three hourly rates depending on 
their shift:

    first shift, $17 per hour,
    second shift, $18.50 per hour,
    third shift, $22 per hour.

Each factory worker might work any number of hours per week and any hours 
greater than 40 are paid at one and one-half times the usual rate. In addition, 
second-shift and third-shift workers can elect to participate in the retirement 
plan, for which 3% percent of the worker’s gross pay is deducted from the paychecks. 
Write the AcmePay program that prompts the user for hours worked and the shift 
number; if the shift number is 2 or 3, prompt the user to enter the worker’s choice 
to participate in the retirement plan (1 for "yes", 2 for "no"). Display (1) the 
hours worked, (2) the shift, (3) the hourly pay rate, (4) the regular pay, (5) overtime 
pay, (6) the total of regular and overtime pay, (7) the retirement deduction, if any, 
and (8) the net pay.

An example of the program is shown below:

Please enter shift - 1, 2, or 3 >> 3
Please enter hours worked (can be a fraction) >> 55
Do you want to participate in the retirement plan?
   Enter 1 for Yes and 2 for No >> 1
Hours worked is    55.0
Shift:             3
Hourly pay rate is 22.0
Regular pay is     880.0
Overtime pay is    495.0
Retirement deduction is 41.25
     Net pay is..............1333.75

*/
//
import java.util.Scanner;
public class AcmePay {
    //
    public static void main(String[]args){
        //
        final double firstShiftRate = 17; //per hour
        final double secondShiftRate = 18.50; //per hour
        final double thirdShiftRate = 22; //per hour
        final double overTimeRate = 1.5;
        //
        Scanner inputEmployee = new Scanner(System.in);
        System.out.println("Shifts: 1, 2, or 3");
        System.out.print("Please enter your shift >> ");
        int workerShiftChoice = inputEmployee.nextInt();
        System.out.print("please enter your hours >> ");
        double workerHours = inputEmployee.nextDouble();
        
        //--------------------calc pay
        final int shiftOne =1;
        final int shiftTwo=2;
        final int shiftThree=3;
        double overtimePay=0.0;
        double grossPay=0.0;
        double setShiftRate=0.0;
        if (workerShiftChoice == shiftOne){
            //
            setShiftRate = firstShiftRate;
        }else if(workerShiftChoice == shiftTwo){
            //
            setShiftRate = secondShiftRate;
        }else if(workerShiftChoice == shiftThree){
            //
            setShiftRate=thirdShiftRate;
        }

        //calc overtime and gross pay
        double regularPay=0.0;
        if (workerHours>40.0){
            //
            double extraHours = workerHours-40.0;
            regularPay = setShiftRate * (workerHours - extraHours);
            overtimePay= extraHours*setShiftRate*overTimeRate;
        }else{
            //
            regularPay=setShiftRate*workerHours;
        }
        grossPay = regularPay+overtimePay;

        //---------------------------------------------------calc retirement deduction
        double retirementDeduction = 0.0;
        if(workerShiftChoice == 2 || workerShiftChoice == 3){
            //
            System.out.print("Do you want to participate in the retirement plan? (Enter 1 for Yes, 2 for No)\n >>");
            int retirementChoice = inputEmployee.nextInt();
            if (retirementChoice == 1) {
                retirementDeduction = 0.03 * grossPay;
            }
        }
        inputEmployee.close();

        //calc NET pay
        double netPay= grossPay - retirementDeduction;
        // Display results
        System.out.println("Hours worked: " + workerHours);
        System.out.println("Shift: " + workerShiftChoice);
        System.out.println("Hourly pay rate: " + setShiftRate);
        System.out.println("Regular pay is $" + regularPay);
        System.out.println("Overtime pay is $" + overtimePay);
        System.out.println("Total pay is $" + grossPay);
        System.out.println("Retirement deduction: " + retirementDeduction);
        System.out.println("Net pay is................: " + netPay);
        //
    }
    //
}
