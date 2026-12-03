using System;
using System.Collections.Generic;

namespace jones_park_project_2;

// `````````````````````````````Enum & Struts`````````````````````````````````````````

// MediaCondition: new, preowned, notowned
public enum MediaCondition
{
    New,
    PreOwned,
    Archive
}

public struct ReleaseDateStruct
{
    public int Year;
    public int Month;

    // const
    public ReleaseDateStruct(int year, int month = 1, int day = 1)
    {
        Year = year;
        Month = month;
    }
    
    // ToString for display
    public override string ToString()
    {
        if (Month > 0)
            return $"{Year}-{Month}";
        else
            return $"{Year}"; // default
    }
}

// `````````````````````````````Interfaces```````````````````````````````
// REQS
// - Must implement IComparable
// - Must have a minimum of 2 additional custom interfaces
// - Interfaces should represent meaningful capabilities to 
//     some but not all derived classes. Interfaces are
//     meant to be something unique to one or a few but not all derived classes.

// compare things?
public interface IComparable;

// show a review for the specific media (not sure how to implement this yet)
public interface IReviewable
{
    int OneThroughFiveRating { get; set; } // 1-5
    string ReviewComment { get; set; } // a quote to display
    string ShowReview(int arg); // an action for my review
}

// IBorrowable (for media that can be loaned out, maybe add the ability to borrow and return?)
public interface IBorrowable
{
    bool IsBorrowed { get; set; }
    void Borrow();
    void ReturnBorrowed();
}
// IFavorable
public interface IFavorable
{
    bool IsFavorable { get; set; }
    void Favor();
}
// IFetchMediaMetaData <NOT IMPLEMENTED, Used for future file handling if i want handle actual files>

// ````````````````````````````````````````````````````````````````````

// ````````````````````````````````````````````````````````````````````
// ``````````````````````````MAIN CLASS````````````````````````````````
// ````````````````````````````````````````````````````````````````````
// 
// - Must be explicitly marked abstract
// - Must have a minimum of 3 properties common to all types
// - Must have a minimum of 2 abstract methods that all derived classes MUST implement
// - Must implement IComparable interface by comparing objects by a meaningful property, like price, size, amount.
// - Must include a default constructor that all derived classes call using base() (as done in example)

// CMedia, the main class that all media derive from
public abstract class Cmedia : IComparable
{
    // vars, a title/name, date, creators
    public string Name {  get; set; }
    public List<string> Artists { get; set; } = new List<string>(); // if more than one exist :)
    public string SummeryOfObject { get; set; }
    public ReleaseDateStruct ReleaseDate { get; set; }  // MY NEW STRUCT
    public MediaCondition Condition { get; set; } = MediaCondition.New; // MY NEW ENUM
    
    // contructor
    public Cmedia(string name, List<string> artists, string summery,  ReleaseDateStruct releaseDate)
    {
        Name = name;
        Artists = artists;
        SummeryOfObject = summery;
        ReleaseDate = releaseDate;
    }
    
    // methods
    // compare teh derived media to what is called? (CompareMTo using IComparable?),
    // will probibly ccompare for a sort for dates or something
    public int CompareTo(object obj)
    {
        // if obj is of Cmedia, return the value of the date minused by the old date
        if (obj is Cmedia other)
        {
            return this.ReleaseDate.Year.CompareTo(other.ReleaseDate.Year);
        }
        return 1;
    }
    // returns the Default stats
    public string GetDefaultStats()
    {
        return $"Name: {Name}, DateCreated: {ReleaseDate}, Artists: {string.Join(", ", Artists)}, ";
    }
    // abstract methods
    public abstract string GetSummery(); // used for a general summery for each media
    public abstract string GetUniqueDetails(); // returns the values of the object when called
}

// ````````````````````````````````````````````````````
// ``````````````````CHILD CLASSES`````````````````````
// ````````````````````````````````````````````````````
// REQS
// - Must have a minimum of 3 derived classes
// - Each derived class must override ALL abstract methods from base class
// - Each derived class must include at least 1 unique property for that type
// - Derived classes must use some interfaces, but all derived classes 
//     should not use all interfaces, interfaces should be more specific and apply 
//     to some but not all derived classes, if they apply to all they are not interfaces.

// VideoM
public class VideoM : Cmedia, IReviewable
{
    // vars: watch, company, studio
    public double WatchDuration { get; set; } // it will be formatted as minutes
    public string PublishingCompany { get; set; } // the company the distributes/ sent the movie/ video media
    public string Studio { get; set; } //
    //Review vars
    public int OneThroughFiveRating { get; set; }
    public string ReviewComment { get; set; }
    
    // contructor
    public VideoM(string name, List<string> artists, string summery, ReleaseDateStruct releaseDate, double watchDuration, 
        string publishingCompany, string studio, int rating, string comment, MediaCondition condition) : 
        base(name, artists, summery, releaseDate)
    {
        //
        WatchDuration = watchDuration;
        PublishingCompany = publishingCompany;
        Studio = studio;
        Condition = condition;
        //review
        OneThroughFiveRating = rating;
        ReviewComment = comment;
    }
    
    // methods
    // default stats plus
    public override string GetUniqueDetails()
    {
        return GetDefaultStats() + $"Duration: {WatchDuration}mins, Studio: {Studio}, Dist: {PublishingCompany}, Cond: {Condition}";    
    }
    //                                  [nice operator >:)]
    public override string GetSummery() => SummeryOfObject;
    
    // show the review
    public string ShowReview(int arg)
    {
        // if arg is 0, return either 1-5 rating, or ReviewComment
        switch (arg)
        {
            case 0: return $"{OneThroughFiveRating}, WOW, W Videos";
            case 1: return ReviewComment;
            default: return "error, argument not recognized for ShowReview()";
        }
    }
}

// MusicM
public class MusicM : Cmedia
{
    // vars: duration, Genre, Mood?
    public double DurationOfSong { get; set; }
    public string GenreOfTheSong { get; set; }
    public string TheMoodOfTheSong { get; set; }
    
    // contructor
    public MusicM(string name, List<string> artists, string summery, ReleaseDateStruct releaseDate, double durationOfTheSong, 
        string genreOfTheSong, string theMoodOfTheSong, MediaCondition condition) : 
        base(name, artists, summery, releaseDate)
    {
        DurationOfSong = durationOfTheSong;
        GenreOfTheSong = genreOfTheSong;
        TheMoodOfTheSong = theMoodOfTheSong;
        Condition = condition;
    }
    
    public override string GetUniqueDetails()
    {
        return GetDefaultStats() + $"Duration: {DurationOfSong},  Genre: {GenreOfTheSong}, TheMood: {TheMoodOfTheSong}";
    }

    public override string GetSummery() => SummeryOfObject;
}

// BookM
public class BookM : Cmedia, IReviewable
{
    // vars: WordCount, [future]IsAPartOfASeries, [future, involves IsAPartOfASeries]SeriesVolumeNum
    public int WordCount { get; set; }
    public bool IsAPartOfASeries { get; set; }
    //Review vars
    public int OneThroughFiveRating { get; set; }
    public string ReviewComment { get; set; }
    
    //const
    public BookM(string name, List<string> artists, string summery,  ReleaseDateStruct releaseDate, 
        int wordCount, bool isAPartOfASeries, int rating, string comment, MediaCondition condition): 
        base(name, artists, summery, releaseDate)
    {
        //
        WordCount = wordCount;
        IsAPartOfASeries = isAPartOfASeries;
        Condition = condition;
        //review
        OneThroughFiveRating = rating;
        ReviewComment = comment;
    }

    // methods
    public override string GetUniqueDetails()
    {
        string seriesYesOrNo = IsAPartOfASeries ? "Yes" : "No";
        return GetDefaultStats() + $"Words: {WordCount}, Is a Series[{seriesYesOrNo}]";
    }
    //
    public override string GetSummery() => SummeryOfObject;
    //
    public string ShowReview(int arg)
    {
        // if arg is 0, return either 1-5 rating, or ReviewComment
        switch (arg)
        {
            case 0: return $"{OneThroughFiveRating}";
            case 1: return $"{ReviewComment}";
            default: return $"error, argument " + arg + " not recognized for ShowReview()";
        }
    }
}

