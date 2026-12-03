<!DOCTYPE html>
<html>
  <body>                                                                                      
    <h1>My First PHP Page</h1>                                                          

    <?php                                                                               
      echo "Hello World!<br>";                                                    

      //prints the day-date-month-year-time-AM||PM
        // how it works(as far as i know:): 
        // [Full day of the week] 
        // [Day of the month without leading zeros] 
        // [English ordinal suffix] 
        // [Escaped "of" (so PHP doesn't treat 'f' as a code)] 
        // [Full month name] [4-digit year] 
        // [12-hour time with leading zeros and AM/PM]
      echo gmdate("l jS \of F Y h:i:s A");
    ?>
  </body>
<html>
