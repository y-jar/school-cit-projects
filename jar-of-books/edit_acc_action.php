<?php
session_start();
require "db.php";
header("Content-Type: application/json");

// kick if not valid
if (!isset($_SESSION["user_id"])) {
    echo json_encode(["message" => "Not authorized"]);
    exit;
}

//vars & userID
$user_id = $_SESSION["user_id"];
$username = trim($_POST["username"] ?? "");
$email = trim($_POST["email"] ?? "");
$address = trim($_POST["address"] ?? "");
$city = trim($_POST["city"] ?? "");
$zip = trim($_POST["zip"] ?? "");

//============================Check User Entered Data================================

// check username
if ($username === "") {
    echo json_encode(["message" => "Username cannot be empty silly."]);
    exit;
}
if (strlen($username) > 25) {
    echo json_encode(["message" => "Username cannot exceed 25 characters."]);
    exit;
}
if (!preg_match('/^[a-zA-Z0-9_]+$/', $username)) {
    echo json_encode(["message" => "Username can only contain letters, numbers, and underscores."]);
    exit;
}

// check email, can be null
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
    echo json_encode(["message" => "Invalid email format."]);
    exit;
}
if (strlen($email) > 45) {
    echo json_encode(["message" => " The Email cannot exceed 45 characters."]);
    exit;
}

// check zip
if ($zip !== "" && (strlen($zip) !== 5 || !ctype_digit($zip))) {
    echo json_encode(["message" => "Zip code must be exactly 5 digits."]);
    exit;
}

// check userName uniqueness
$check = $conn->prepare("SELECT user_id FROM users WHERE username = ? AND user_id != ?");
$check->bind_param("si", $username, $user_id);
$check->execute();
$check->store_result();
if ($check->num_rows > 0) {
    echo json_encode(["message" => "That username is already taken. Try a diffrent one :)"]);
    exit;
}

// update if it work
$stmt = $conn->prepare("UPDATE users SET username = ?, email_user = ?, address_line = ?, city = ?, zip_code = ? WHERE user_id = ?");
$stmt->bind_param("sssssi", $username, $email, $address, $city, $zip, $user_id);

if ($stmt->execute()) {
    //update the session username in case they changed it sucsessfully
    $_SESSION["username"] = $username; 
    echo json_encode(["success" => true, "message" => "Profile updated successfully!"]);
} else {
    echo json_encode(["success" => false, "message" => "Error updating profile."]);
}
?>