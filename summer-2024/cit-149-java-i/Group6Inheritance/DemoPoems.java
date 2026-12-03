//
/*
Create an application called DemoPoems that prompts the user for 
the type of Poem to be created using an integer 1 through 4.

    Couplet
    Limerick
    Haiku
    Plain poem

Continue to re-prompt the user until a valid number is entered. 
Then prompt the user for the title. If it is a plain Poem, also 
prompt the user for the number of lines. Instantiate the correct 
object, and display its details.

An example of the program is shown below:

What type of poem do you want to create?
Enter 1 for couplet, 2 for limerick,
3 for haiku, or 4 for plain poem. >> 2
Enter title >> My Little Limerick
Poem: My Little Limerick   Lines: 5
*/
//

import java.util.Scanner;

public class DemoPoems {
    //
    public static void main(String[]args){
        //
        Scanner input = new Scanner(System.in);

        int choice;
        do{
            //
            System.out.println("What type of poem do you want to create?");
            System.out.println("Enter 1 for couplet, 2 for limerick,");
            System.out.println("3 for haiku, or 4 for plain poem. >> ");
            choice=input.nextInt();
        }while(choice<1||choice>4);

        input.nextLine();

        System.out.print("Enter title >> ");
        String title=input.nextLine();
        Poem poemOBJ;//set the object :3
        if(choice ==4){
            //
            System.out.print("Enter number of lines >> ");
            int lines=input.nextInt();
            input.nextLine();
            poemOBJ =new Poem(title, lines);
            display(poemOBJ);
        }else{
            poemOBJ = createPoemForChoice(choice,title);
            //if not the normal set one of the preset ones using 'choice'
        }
        input.close();
        //
    }//end of:
    public static void display(Poem poemOut) {
        System.out.println("Poem: " + poemOut.getTitle() + "   Lines: " + poemOut.getLines());
    }
    public static Poem createPoemForChoice(int choice, String title){
        //
        switch (choice) {
            case 1:
                return new Couplet(title);
            case 2:
                return new Limerick(title);
            case 3:
                return new Haiku(title);
            default:
                return new Poem(title, 0); // Default (shouldn't happen)
        }
    }
    //
}

