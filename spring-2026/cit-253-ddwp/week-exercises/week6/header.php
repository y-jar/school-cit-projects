<!-- This doc makes making the navigation way easier and more repeatable -->

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <!-- <script src="js/state-page-scripts.js"></script> -->
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BookJar</title>
    <style>
      body { 
        font-family: sans-serif; 
        background-color: #f0f2f5; /* Light grey background */
        display: flex; 
        flex-direction: column; 
        align-items: center; 
        padding: 20px;
      }
      .island {
        background-color: white;
        padding: 30px;
        border-radius: 20px; /* Rounded corners */
        box-shadow: 0 4px 6px rgba(0,0,0,0.1); /* Soft shadow */
        max-width: 600px;
        width: 100%;
        text-align: center;
      }
      .nav-box {
        display: inline-block;
        background-color: #e7f3ff;
        color: #007bff;
        padding: 15px 25px;
        margin: 10px;
        border-radius: 12px;
        text-decoration: none;
        font-weight: bold;
        transition: 0.3s;
      }
      .nav-box:hover {
        background-color: #007bff;
        color: white;
      }

      /* Simple table styling to match the island look */
      table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 20px;
      }
      th, td {
        padding: 12px;
        border-bottom: 1px solid #eee;
        text-align: left;
      }
    </style>
</head>
<body>

<div class="island">
  <h1>Navigation</h1>
  <nav>
    <a href="index.php" class="nav-box">Home</a>
    <a href="contactlist.php" class="nav-box">View Contacts</a>
    <a href="phprog1.php" class="nav-box">my first php page</a> 
    <a href="state-page.php" class="nav-box">State Page</a> 
  </nav>
</div>

<br>