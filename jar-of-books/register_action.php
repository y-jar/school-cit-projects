<?php
require "db.php";

header("Content-Type: application/json");

// grab data from sender
$username = trim($_POST["username"] ?? "");
$email    = trim($_POST["email"]    ?? "");
$password =      $_POST["password"] ?? "";

// ==================================basic checks=============================
if ($username === "" || $password === "") {
    echo json_encode([
        "success" => false,
        "message" => "Username and password are required."
    ]);
    exit;
}

// santitize usrname
$username = preg_replace('/[^a-zA-Z0-9_]/', '', $username);
//
// validate username length
if (strlen($username) < 3 || strlen($username) > 25) {
    echo json_encode([
        "success" => false,
        "message" => "Username must be 3-25 characters."
    ]);
    exit;
}
//
// make sure username isn't taken
$check = $conn->prepare("SELECT user_id FROM users WHERE username = ?");
$check->bind_param("s", $username);
$check->execute();
$check->store_result();
 
if ($check->num_rows > 0) {
    echo json_encode([
        "success" => false,
        "message" => "That username is already taken."
    ]);
    exit;
}
$check->close();

// Check email format
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
    echo json_encode([
        "success" => false,
        "message" => "Invalid email format."
    ]);
    exit;
}

// validate password length
if (strlen($password) < 6) {
    echo json_encode([
        "success" => false,
        "message" => "Password must be at least 6 characters."
    ]);
    exit;
}
//===============================main content==================================

// hash the password before storing #seemsLikeIShouldDoThat
$hashed = password_hash($password, PASSWORD_DEFAULT);

// make user
$stmt = $conn->prepare("INSERT INTO users (username, password, email_user) VALUES (?, ?, ?)");
$stmt->bind_param("sss", $username, $hashed, $email);

if ($stmt->execute()) {
    echo json_encode([
        "success" => true,
        "message" => "Account created! You can now login."
    ]);
} else {
    echo json_encode([
        "success" => false,
        "message" => "Something went wrong. Try again."
    ]);
}

$stmt->close();
$conn->close();
?>
