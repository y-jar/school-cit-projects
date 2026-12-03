//
public class Haiku extends Poem{
    private static final int HAIKU_LINES = 3;

    public Haiku(String title) {
        super(title, HAIKU_LINES);//super calls the parent constructor to do it's job
    }
}
