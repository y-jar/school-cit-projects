<?php
$conn = new mysqli("localhost", "root", "aa", "jonesPark-JarOfBooks");

if ($conn->connect_error) {
    die("Connection failed: " . $conn->connect_error);
}
?>
