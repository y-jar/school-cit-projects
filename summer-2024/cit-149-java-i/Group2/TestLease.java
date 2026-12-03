//
import java.util.Scanner;
public class TestLease {
    //
    public static void main(String[] args){
        /*
        Lease lease1 = getData(new Lease());
        Lease lease2 = getData(new Lease());
        Lease lease3 = getData(new Lease());
        Lease lease4 = getData(new Lease());
        */
        //
    }
    //
    public static Lease getData(Lease leaseObject){
        //
        //
        Scanner input = new Scanner(System.in);
        System.out.print("enter name");
        String name = input.nextLine();
        System.out.print("enter apartment number");
        int aptNumber = input.nextInt();
        System.out.print("enter rent");
        double rent = input.nextDouble();
        System.out.print("enter term(months)");
        int term = input.nextInt();
        input.close();
        //
        leaseObject.setName(name);
        leaseObject.setAptNumber(aptNumber);
        leaseObject.setRent(rent);
        leaseObject.setTerm(term);
        //
        return new Lease();
        //
    }
    //
    //
}
