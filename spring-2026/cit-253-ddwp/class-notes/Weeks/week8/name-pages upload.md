the picker
```php
<!-- REDO -->

<!-- the same as the other one, -->

<?php include 'header.php'; ?>

  

<h1>AJAX Last-Name-contact Search</h1>

<p>Select a last name to see contact locations instantly:</p>

  

<form>

<label for="last_name_select">Choose a Last Name:</label>

<select id="last_name_select" name="last_name">

<option value="">-- No Selection Yet --</option>

<?php

$conn = new mysqli("localhost", "root", "Yiniln*8", "pjones0297");

  

if ($conn->connect_error) {

die("Connection failed: " . $conn->connect_error);

}

  

$sql = "SELECT DISTINCT name_last FROM contact ORDER BY name_last ASC";

$result = $conn->query($sql);

  

if ($result->num_rows > 0) {

while($row = $result->fetch_assoc()) {

echo '<option value="'.$row["name_last"].'">'.$row["name_last"].'</option>';

}

}

$conn->close();

?>

</select>

<button type="button" onclick="loadLastNameContacts()">Find Contacts</button>

</form>

  

<hr>

<div id="lastname_results"></div>

  

<script>

function loadLastNameContacts() {

// vars from the dropdown

var sel = document.getElementById('last_name_select');

var val = sel.options[sel.selectedIndex].value;

// check to save resources (was from a recomendation

// from someone in a call with me,

// seems like something you would like)

if (val == "") {

document.getElementById("lastname_results").innerHTML = "";

return;

}

  

// make object and set the similar paramiter but now for the unique last

// name

var param = "last_name=" + val;

var xhttp = new XMLHttpRequest();

// set up input

xhttp.onreadystatechange = function() {

if (this.readyState == 4 && this.status == 200) {

document.getElementById("lastname_results").innerHTML = this.responseText;

}

};

  

// Send

xhttp.open("POST", "lastname-contacts.php", true);

xhttp.setRequestHeader("Content-type", "application/x-www-form-urlencoded");

xhttp.send(param);

}

</script>

  

<?php include 'footer.php'; ?>
```

the output file
```php
<!-- REDO -->

<!-- the output file -->

<?php

// Connect

$conn = new mysqli("localhost", "root", "Yiniln*8", "pjones0297");

//

if ($conn->connect_error) {

die("Connection failed: " . $conn->connect_error);

}

  

// ``````````````````````````Get data``````````````````````````````

// sanatise

$safe_name = $conn->real_escape_string($_POST['last_name']);

  

// query

$stmt = $conn->prepare("SELECT name_first, city FROM contact WHERE name_last = ?");

$stmt->bind_param("s", $safe_name);

$stmt->execute();

$result = $stmt->get_result();

  

// ````````````````````````````Output````````````````````````````

// header, show the unique name using a cleaned name var

echo "<h3>Results for Last Name: " . htmlspecialchars($safe_name) . "</h3>";

//

if ($result->num_rows > 0) {

// header

echo '<hr><center><table border="1" style="width:100%">

<tr>

<th>First Name</th>

<th>City</th>

</tr>';

// output the table

while($row = $result->fetch_assoc()) {

echo "<tr>

<td>" . htmlspecialchars($row['name_first']) . "</td>

<td>" . htmlspecialchars($row['city']) . "</td>

</tr>";

}

echo '</table></center></hr>';

} else {

echo "No contacts found with that last name.";

}

  

// end connection

$conn->close();

?>
```