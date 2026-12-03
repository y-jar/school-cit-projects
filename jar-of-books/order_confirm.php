<?php
session_start();
require "db.php";

if (!isset($_SESSION["user_id"])) {
    header("Location: login.php");
    exit;
}

$order_id = intval($_GET["order_id"] ?? 0);
?>
<!DOCTYPE html>
<html>
<head>
    <title>Order Confirmed - Jar of Books</title>
</head>
<body>
    <h2>Order Confirmed!</h2>
    <p>Thank you for shopping at Jar of Books.</p>
    <p>Your order ID is: <strong><?php echo $order_id; ?></strong></p>
    <a href="dashboard.php">Back to Dashboard</a>
</body>
</html>