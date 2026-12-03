<!-- inports the formatting of the page :) so i dont have to keep writing out the basic elements -->
<?php include 'header.php'; ?>
<h1>Contacts List</h1>
<?php
$servername = "localhost";
$username = "root";
$password = "Yiniln*8";
$dbname = "pjones0297"; 

// Create connection with needed きが
$conn = new mysqli($servername, $username, $password, $dbname);
// or if i want to remove the declairation of the other vars, i can do this
// $conn = new mysqli("localhost", "root", "Yiniln*8", "pjones0297");

// Check connection, die, if no connection could be established
if ($conn->connect_error) {
    die("Connection failed: " . $conn->connect_error); // die just kills the connection, quite violent programing is.. (yoda)
}
echo "Connected successfully ";

// list contact section!!
// needed data from contacts: name_last, name_first, state_name
$my_sql_query = "SELECT contact.name_last, contact.name_first, state_demo.state_name 
        FROM contact 
        JOIN state_demo ON contact.state = state_demo.state_code 
        ORDER BY contact.name_last ASC"; // start a connection with the table contacts
$result = $conn->query($my_sql_query); // start a query using $sql on a connection var

// start displaying my data if the rows/tables are actually filled with data
// the while loop starts another table interaction with the state_demo table
if ($result->num_rows > 0) {
    // Start the table and create the header row (in the while, it will add the other rows)
    echo '<table border="1" cellpadding="5" cellspacing="0">';
    echo '<tr>
            <th>Last Name</th>
            <th>First Name</th>
            <th>State</th>
            </tr>';
    // Output data of each row
    // This also each iteration, will add a new row each time
    while($row = $result->fetch_assoc()) {
        echo "<tr>";
            echo "<td>" . $row["name_last"] . "</td>";
            echo "<td>" . $row["name_first"] . "</td>";
            echo "<td>" . $row["state_name"] . "</td>";
        echo "</tr>";
    }
} else {
    // if no data is found in result
    echo "0 results found.";
}
$conn->close();
echo "Successfully listed contacts";
?>

<!-- for the end of my new document layout -->
<?php include 'footer.php'; ?>