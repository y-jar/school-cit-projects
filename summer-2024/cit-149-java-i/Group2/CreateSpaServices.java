//
import java.util.Scanner;
public class CreateSpaServices {
    //
    public static void main(String[] args){
        //
        String service;
        double price;
        //objects
        SpaService firstService = new SpaService();
        SpaService secondService = new SpaService();
        //
        Scanner keybord = new Scanner(System.in);
        //---------------------------------------first service object
        System.out.print("enter service >>> ");
        service = keybord.nextLine();
        System.out.print("enter price >>> ");
        price = keybord.nextDouble();
        //
        firstService.setServiceDescription(service);
        firstService.setPrice(price);
        //
        keybord.nextLine();
        //---------------------------------------second service object
        System.out.print("enter service >>> ");
        service = keybord.nextLine();
        System.out.print("enter price >>> ");
        price = keybord.nextDouble();
        secondService.setServiceDescription(service);
        secondService.setPrice(price);
        keybord.close();
        //print 1st
        System.out.println("First service details:");
        System.out.println(firstService.getServiceDescription()+ " $"+ firstService.getPrice());
        //print 2nd
        System.out.println("Second service details:");
        System.out.println(secondService.getServiceDescription()+ " $"+ secondService.getPrice());
        //
    }
    //
}
