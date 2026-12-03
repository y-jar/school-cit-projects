using System;
using System.Collections.Generic;
using Avalonia.Controls;
using Avalonia.Interactivity;
using Avalonia.Media;

namespace jones_park_project_2;

public partial class MainWindow : Window
{
    private List<Cmedia> mediaListStorage = new List<Cmedia>();
    public MainWindow()
    {
        InitializeComponent();
        SeedMedia();
    }
    
    // for debugging 
    private void SeedMedia()
    {
        //add media to the storage list
        // a vid (One of my favs)
        mediaListStorage.Add(new VideoM(
            "Interstellar", new List<string> { "Christopher Nolan" }, 
            "A team of explorers travel through a wormhole in space.", new ReleaseDateStruct(2014, 1) ,
            169.0, "Paramount", "Syncopy", 5, "Best space movie ever.", MediaCondition.Archive));

        // song
        mediaListStorage.Add(new MusicM(
            "Starman", new List<string> { "David Bowie" }, 
            "A classic glam rock track about an alien waiting in the sky.", new ReleaseDateStruct(1972, 2) ,
            256.0, "Rock", "Hopeful", MediaCondition.PreOwned));

        // a book (W book mind you)
        mediaListStorage.Add(new BookM(
            "Dune", new List<string> { "Frank Herbert" }, 
            "A complex sci-fi epic set on the desert planet Arrakis.", new ReleaseDateStruct(1965,3) ,
            188000, true, 4, "A bit slow at the start, but worth the read."
            , MediaCondition.New));

        // and refresh
        UpdateMediaListDataSide();
    }
    
    // ```````````````Methods for all:````````````````````````

    public void UpdateMediaListDataSide()
    {
        //
        MyMediaList.Items.Clear();
        // add each Cmedia object fromlthe storage into the MyMediaList combobox
        foreach (Cmedia item in mediaListStorage)
        {
            MyMediaList.Items.Add(item.Name);
        }
    }
    
    // yoink condition from radio buttons
    private MediaCondition GetSelectedCondition()
    {
        if (RdoConditionNew.IsChecked == true) return MediaCondition.New;
        if (RdoConditionPreOwned.IsChecked == true) return MediaCondition.PreOwned;
        if (RdoConditionArchive.IsChecked == true) return MediaCondition.Archive;
        return MediaCondition.New; // default
    }

    public void ClearAllFields()
    {
        //base
        TxtTitleBox.Text = string.Empty;
        TxtDateBox.Text = string.Empty;
        TxtDateMonth.Text = string.Empty;
        TxtArtistBox.Text = string.Empty;
        TxtSummeryBox.Text = string.Empty;
        
        // Media Specific Fields
        RdoConditionNew.IsChecked = true;
        //video
        TxtWatchDuration.Text = string.Empty;
        TxtPublishingCompany.Text = string.Empty;
        TxtStudio.Text = string.Empty;
        //music
        TxtSongDuration.Text = string.Empty;
        TxtSongGenre.Text = string.Empty;
        TxtSongMood.Text = string.Empty;
        //book
        TxtWordCount.Text = string.Empty;
        CmbBookMediaSeriesYesOrNo.SelectedIndex = -1;
    }
    
    // this handles any calls for errors or pop ups that need a pop up
    // args title and mssg are alls thats needed.
    private async void ShowMessage(string title, string message)
    {
        //  a new window object
        var messageWindow = new Window
        {
            Title = title,
            Width = 120,
            Height = 200,
            Background = Brushes.Coral,
            // basic stack pannel for a better handling on what i want it to look :)
            Content = new StackPanel
            {
                Margin = new Avalonia.Thickness(20),
                Spacing =  20,
                // contents that is to be passed is going here (my message)
                Children =
                {
                    new TextBlock { Text = message, TextWrapping = Avalonia.Media.TextWrapping.Wrap,},
                    new Button
                    {
                        // a simple okay button
                        Content = "Ok",
                        HorizontalAlignment = Avalonia.Layout.HorizontalAlignment.Center,
                        Width = 50
                    }
                }
            }
        }; // end of window object
        
        // had to google this, the avalonia tutorials didnt really cover this well
        // like Huh...
        var okayButtonThing = ((StackPanel)messageWindow.Content).Children[1] as Button;
        if (okayButtonThing != null)
        {
            okayButtonThing.Click += (s, e) => messageWindow.Close();
        }
        
        // note: apperently this reqires the async modifier on the parent method
        await messageWindow.ShowDialog(this);
    } // end of showMessage
    
    // ```````````````````````````````````````````````````````
    // ```````````````````````````````````````````````````````
    // ```````````````````````````````````````````````````````
    // this clears the textboxes
    private void BTNClearAllEntryFields_OnClick(object? sender, RoutedEventArgs e)
    {
        ClearAllFields();
    }

    private void BTNClearAllMediaStored_OnClick(object? sender, RoutedEventArgs e)
    {
        mediaListStorage.Clear();
        MyMediaList.Items.Clear();
    
        // Reset the right side UI
        TxtTitle.Text = "TitlePlaceHolder";
        TxtBlkStatsContents.Text = "PlaceHolder Content That Fills Space";
        TxtBlkArtistsList.Text = "The Artists Will Show Here";
        TxtBlkSummary.Text = string.Empty;
    }

    private void BTNAddFieldsToNewObject_OnClick(object? sender, RoutedEventArgs e)
    {
        try
        {
            // validate base values
            if (string.IsNullOrWhiteSpace(TxtTitleBox.Text) ||
                string.IsNullOrWhiteSpace(TxtDateBox.Text) ||
                string.IsNullOrWhiteSpace(TxtArtistBox.Text) ||
                string.IsNullOrWhiteSpace(TxtSummeryBox.Text))
            {
                ShowMessage("Error", "Please fill all the fields, or check for empty space");
                return;
            }
            
            // check year
            if (!int.TryParse(TxtDateBox.Text, out int year))
            {
                ShowMessage("Error", "Date Input Error: Please enter only a valid 4-digit Year" +
                                     " No other characters allowed.");
                return;
            }
            // check month
            string monthText = TxtDateMonth.Text.Trim(); 
            if (!int.TryParse(monthText, out int month))
            {
                ShowMessage("Error", "Date Input Error: Month field must be a valid number");
                return;
            }
            //validate month range
            if (month < 1 || month > 12)
            {
                ShowMessage("Error", "Date Input Error: Month must be between 1 and 12 silly.");
                return;
            }
            // check enum values
            MediaCondition condition = GetSelectedCondition();
            
            // 
            //`````````````````````````````````````````````````````````````````````````````
            //make object with no values
            Cmedia? newMedia = null;
            
            // date struct for imput
            ReleaseDateStruct releaseDateInput = new ReleaseDateStruct(year, month);
            
            // Gra and format the common variables first
            string title = TxtTitleBox.Text;
            List<string> artists = new List<string>(TxtArtistBox.Text.Split(',')); 
            string summary = TxtSummeryBox.Text;
            
            // switch: use what is selected in CmbMediaType, and add the data to the object
            switch (CmbMediaType.SelectedIndex)
            {
                case 0: // Video
                    newMedia = new VideoM(title, artists, summary, releaseDateInput, 
                        double.Parse(TxtWatchDuration.Text), 
                        TxtPublishingCompany.Text, TxtStudio.Text,
                        int.Parse(TxtInputRating.Text), TxtInputComment.Text, condition);
                    break;

                case 1: // Music
                    newMedia = new MusicM(title, artists, summary, releaseDateInput, 
                        double.Parse(TxtSongDuration.Text), 
                        TxtSongGenre.Text, TxtSongMood.Text, condition);
                    break;

                case 2: // Book
                    bool isSeries = CmbBookMediaSeriesYesOrNo.SelectedIndex == 0;
                    newMedia = new BookM(title, artists, summary, releaseDateInput,
                        int.Parse(TxtWordCount.Text), isSeries,
                        int.Parse(TxtInputRating.Text), TxtInputComment.Text, condition);
                    break;
            }//end of switch
            
            // add and refriesh data
            if (newMedia != null)
            {
                mediaListStorage.Add(newMedia);
                UpdateMediaListDataSide();
                ClearAllFields();
                ShowMessage("Success", "Media added successfully!");
            }
        } // end of try
        catch (Exception ex)
        {
            ShowMessage("Error", "Error: please pick valid media values" + ex.Message);
        } //end of tru
    }

    private void CmbMediaType_OnSelectionChanged(object? sender, SelectionChangedEventArgs e)
    {
        // hide
        PanelVideo.IsVisible = false;
        PanelMusic.IsVisible = false;
        PanelBook.IsVisible = false;
        PanelReview.IsVisible = false;
        // set what is visuble: video, music, book
        switch (CmbMediaType.SelectedIndex)
        {
            case 0: 
                PanelVideo.IsVisible = true;
                PanelReview.IsVisible = true;
                break;
            case 1: 
                PanelMusic.IsVisible = true;
                PanelReview.IsVisible = false;
                break;
            case 2: 
                PanelBook.IsVisible = true;
                PanelReview.IsVisible = true;
                break;
        }
    }

    // this on a selection of a media on the left side will load all the contents to the right side
    private void MyMediaList_OnSelectionChanged(object? sender, SelectionChangedEventArgs e)
    {
        int selectedIndex = MyMediaList.SelectedIndex; // sets the index from the ListBox
        if (selectedIndex == -1) return; // stop if empty

        // grab the object from the index in the list
        Cmedia selectedItem = mediaListStorage[selectedIndex];

        // object, show us your stats! >:)
        TxtTitle.Text = selectedItem.Name;
        TxtBlkArtistsList.Text = string.Join(", ", selectedItem.Artists); 
        
        // GetUniqueDetails() call and set in the text block
        TxtBlkStatsContents.Text = selectedItem.GetUniqueDetails(); 
        TxtBlkSummary.Text = selectedItem.GetSummery();
    
        // check media if it is a reviewable item, then either set values and show, or set PH and hide
        if (selectedItem is IReviewable reviewableItem)
        {
            // if the object implements IReviewable, show the data (my brain)
            TxtBlkRating.Text = reviewableItem.ShowReview(0); // Returns the rating
            TxtBlkComment.Text = $"\"{reviewableItem.ShowReview(1)}\""; // returns the comment
            // make sure the text is visible if my user privouslu used or made a music obj.
            TxtBlkRating.IsVisible = true;
            TxtBlkComment.IsVisible = true;
        }
        else
        {
            // music dont have it, so dont show it
            TxtBlkRating.Text = "N/A";
            TxtBlkComment.Text = "Individual songs are not reviewable.";
            TxtBlkComment.IsVisible = false;
        }
    }
}