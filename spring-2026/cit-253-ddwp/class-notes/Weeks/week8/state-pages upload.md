the picker
```php
<!-- REDO -->

<!-- this page is for picking and reciving the output data -->

  

<?php include 'header.php'; ?>

  

<h1>AJAX state-Contact Search</h1>

<p>Please Select a state to see Contacts within that state:</p>

  

<!-- `````````````````````````````The form```````````````````````````````````

(use a query to input the list)-->

<form>

<label for="state">Choose State:</label>

<!-- a set of options to select from then a submit button -->

<select id="state_code" name="State">

  

<option value="">No Selection Yet</option>

<!-- ^^default option i forgot to add last time^^

This PHP logic will query my server and then use a while loop to

build the <options>-->

<?php

// connect

$conn = new mysqli("localhost", "root", "Yiniln*8", "pjones0297");

//

if ($conn->connect_error) {

die("Connection failed: " . $conn->connect_error);

}

  

// query the state table for the picker

$sql = "SELECT state_code, state_name FROM state_demo ORDER BY state_name ASC";

$result = $conn->query($sql);

  

// build the picker

if ($result->num_rows > 0) {

while($row = $result->fetch_assoc()) {

echo '<option value="'.$row["state_code"].'">'.$row["state_name"].'</option>';

}

}

// close the connection

$conn->close();

?>

</select>

  

<!-- the submitt button -->

<button type="button" onclick="loadContact()">Show Contacts</button>

</form>

  
  

<div id="contacts"></div>

  

<!-- ``````````````````````````````Output Script````````````````````````````````` -->

<script>

// i think this handles messaging?

function loadContact() {

// vars needed to call the other page to get the requested data

var selectedopt = document.getElementById('state_code'); // get the selection(from <select>)

var usropt = selectedopt.options[selectedopt.selectedIndex]; // use selection to find which code

var param = "state_code=" + usropt.value; // format an output to make the request at the table grab

var xhttp = new XMLHttpRequest(); // makes an request object

  

// this waits for the server to reply

xhttp.onreadystatechange = function() {

// check if 4(ready) and 200(connected or something), then

// then put it() in the contacts div

if (this.readyState == 4 && this.status == 200) {

// This grabs the table from the state-ajax-contacts.php and puts it in the 'contacts' div

document.getElementById("contacts").innerHTML = this.responseText;

}

};

// brain hurt.. ive been learning too much

//

// tells the script WHICH file to go to for the data for the responce

//

// connect

xhttp.open("POST", "state-ajax-contacts.php", true);

// some kind of pkg request or sender

xhttp.setRequestHeader("Content-type", "application/x-www-form-urlencoded");

// now this i know sends the 'state_code=VAR' over as an arg or at least i think so

xhttp.send(param);

}

</script>

  

<?php include 'footer.php'; ?>
```

the output file
```php
<!-- REDO -->

<!-- ajax version also updated directory (personal note) -->

<?php

  

// connect

$conn = new mysqli("localhost", "root", "Yiniln*8", "pjones0297");

  

// SANITIZE (the feedback)

$safe_state_code = $conn->real_escape_string($_POST['state_code']);

//

// query, get name code

$stmt1 = $conn->prepare("SELECT state_name FROM state_demo WHERE state_code = ?");

$stmt1->bind_param("s", $safe_state_code);

$stmt1->execute();

$res1 = $stmt1->get_result();

$state_row = $res1->fetch_assoc();

//

// a header like last one, to display my state name for the user

echo "<h2>Contacts in " . htmlspecialchars($state_row['state_name']) . "</h2>";

  

// Get the contacts

$stmt2 = $conn->prepare("SELECT name_first, name_last, email FROM contact WHERE state = ?");

$stmt2->bind_param("s", $safe_state_code);

$stmt2->execute();

$result = $stmt2->get_result();

  

// echo the table

if ($result->num_rows > 0) {

// my header row

echo '<hr><center><table style="width:50%">

<tr>

<th>First name</th>

<th>Last name</th>

<th>City</th>

</tr>';

// output the data while

while($row = $result->fetch_assoc()) {

echo "<tr>

<td>" . htmlspecialchars($row['name_first']) . "</td>

<td>" . htmlspecialchars($row['name_last']) . "</td>

<td>" . htmlspecialchars($row['city']) . "</td>

</tr>"; // almost forgot to use the htmlspecalchars to output

// kinda tedious

}

echo "</table></center></hr>";

} else {

echo "No contacts found.";

}

  

// end connection

$conn->close();

?>
```