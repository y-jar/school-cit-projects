//
public class PokemonObject 
{
    //
    String basePokeName;
    int baseLevel;
    //this constructor will set the var's values automatically in the args in stead of makeing a 
    //  declation every line for each varible.
    public PokemonObject(String pName, int pLevel)
    {
        //
        basePokeName = pName;
        baseLevel = pLevel;
        //note: use 'this.var' to use the instance varible instead of the local var if they 
        //  look the same and you just wish to specify.
        //
    }

    public void attack()
    {
        //
        System.out.println(basePokeName + " use Attack!");
        //
    }
    //
}
