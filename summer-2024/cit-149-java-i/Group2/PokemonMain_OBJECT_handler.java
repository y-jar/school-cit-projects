public class PokemonMain_OBJECT_handler 
{
    //
    public static void main(String[] args)
    {
        //
        //call
        //         (Object)
        // classname var = 'new' classname()
        PokemonObject P1 = new PokemonObject(null, 0);
        //declare varibles
        P1.basePokeName = "Eevee";
        P1.baseLevel = 23;
        //print/output the object
        System.out.println(P1.basePokeName + " is level "+ P1.baseLevel);

        // another object will use the attack method
        PokemonObject P2 = new PokemonObject(null, 0);
        P2.basePokeName = "PoopyIo";
        P2.baseLevel = 69;
        P2.attack();
        
        //another object where it will take in arguments to set the varibles for name and level.
        //Note: if you have a object that now takes in args you will have to make sure that every 
        //  decration is set to nothing/null/0 to keep it funtionaing
        PokemonObject P3 = new PokemonObject("Booty", 25);
        System.out.println(P3.baseLevel);

        //
    }

    //
}