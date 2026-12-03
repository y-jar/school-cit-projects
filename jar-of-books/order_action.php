<?php
session_start();
require "db.php";
header("Content-Type: application/json");

if (!isset($_SESSION["user_id"])) {
    echo json_encode(["success" => false, "message" => "Session expired."]);
    exit;
}

// vars
$user_id = $_SESSION["user_id"];
$address_status = $_POST["address_confirm"] ?? "";
$cart = $_SESSION["cart"] ?? [];

// ===============CHECKS============================

// valid address check
if ($address_status !== "saved") {
    echo json_encode(["success" => false, "message" => "Invalid shipping selection. Try adding a Kool address!"]);
    exit;
}
// validate cart
if (empty($cart)) {
    echo json_encode(["success" => false, "message" => "Your cart is empty. Add Dune!"]);
    exit;
}

// ================Main logic==========================

// calc total from session cart + my forgotten taxes
$total = 0.0;
foreach ($cart as $item) {
    $total += $item["price"] * $item["quantity"];
}
$tax = $total * 0.07;
$grand_total = $total + $tax;

// TRANSACTION: 
$conn->begin_transaction();

// a try block to prep an insert into the orders table and then do it.
try {
    // insert into order header, NOTE: my status will just be pending due to no actual way to do a full payment
    $stmt = $conn->prepare("INSERT INTO orders (user_id, order_date, total_price, status) VALUES (?, CURDATE(), ?, 'Pending')");
    $stmt->bind_param("id", $user_id, $grand_total);
    $stmt->execute();
    $order_id = $conn->insert_id;

    // prep item statment to insert into orders, and loop each item and insert
    $itemStmt = $conn->prepare("INSERT INTO order_items (order_id, book_id, quantity, price_at_purchase) VALUES (?, ?, ?, ?)");
    //
    foreach ($cart as $book_id => $item) {
        $book_id  = intval($book_id);
        $quantity = intval($item["quantity"]);
        $price    = floatval($item["price"]);
        $itemStmt->bind_param("iiid", $order_id, $book_id, $quantity, $price);
        $itemStmt->execute();
    }

    // commit
    $conn->commit();

    // clear cart
    unset($_SESSION["cart"]);

    // send results [msg and order id]
    echo json_encode([
        "success"  => true,
        "message"  => "Order placed! Thank you for shopping at Jar of Books.",
        "order_id" => $order_id
    ]);
} catch (Exception $e) {
    // roll back conn
    $conn->rollback();

    // send error msg. 
    echo json_encode(["success" => false, "message" => "Something went wrong placing your order. Could you please try again?"]);
}
?>