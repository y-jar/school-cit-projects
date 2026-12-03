<?php
session_start();
require "db.php";

// STARTING STUFF
header("Content-Type: application/json");

//vars
$username = trim($_POST["username"] ?? "");
$password =      $_POST["password"] ?? "";

//check if empty
if ($username === "" || $password === "") {
    echo json_encode(["success" => false, "message" => "Please fill in both fields."]);
    exit;
}

// sanitize username - remove special characters
$username = preg_replace('/[^a-zA-Z0-9_]/', '', $username);
 
// validate username is not empty after sanitization
if (strlen($username) === 0) {
    echo json_encode(["success" => false, "message" => "Invalid username format."]);
    exit;
}

// pull the stored hash for this username
$stmt = $conn->prepare("SELECT user_id, password FROM users WHERE username = ?");
$stmt->bind_param("s", $username);
$stmt->execute();
$stmt->store_result();

if ($stmt->num_rows === 0) {
    echo json_encode(["success" => false, "message" => "Invalid username or password."]);
    exit;
}

$stmt->bind_result($user_id, $hashed);
$stmt->fetch();

// verify the password against the stored hash, exit J.o.b if not, cant have my users doing silly stuff
if (!password_verify($password, $hashed)) {
    echo json_encode(["success" => false, "message" => "Invalid username or password."]);
    exit;
}

// password matched store user in session
$_SESSION["user_id"]  = $user_id;
$_SESSION["username"] = $username;

echo json_encode(["success" => true, "message" => "Login successful!"]);
?>
