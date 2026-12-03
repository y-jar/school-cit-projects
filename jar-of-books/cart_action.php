<?php
session_start();
header("Content-Type: application/json");
require "db.php";

if (!isset($_SESSION["user_id"])) {
    echo json_encode(["success" => false, "message" => "Not logged in."]);
    exit;
}

//grab the vars
$action  = trim($_POST["action"]  ?? ""); // used on check of one of the options below
$book_id = intval($_POST["book_id"] ?? 0); 

// below i do have a check, but just in case, :)
$allowed_actions = ["add", "update", "remove"]; // we love arrays
// if the sent action isnt in the array, return error
if (!in_array($action, $allowed_actions)) {
    echo json_encode(["success" => false, "message" => "Unknown action."]);
    exit;
}

// checks for invalid books
if ($book_id <= 0) {
    echo json_encode(["success" => false, "message" => "Invalid book."]);
    exit;
}

// returns count total items in cart when called
function cartCount() {
    $count = 0;
    if (empty($_SESSION["cart"])) return 0; // incase it is empty
    foreach ($_SESSION["cart"] as $item) {
        $count += $item["quantity"];
    }
    return $count;
}




// if add, add to cart, and update the link $count
if ($action === "add") {
    // verify the book exists and is in stock
    $stmt = $conn->prepare("SELECT title, price, stock_status FROM books WHERE book_id = ?");
    $stmt->bind_param("i", $book_id);
    $stmt->execute();
    $row = $stmt->get_result()->fetch_assoc();
    // my book isnt found, and my book isnt in stock
    if (!$row) {
        echo json_encode(["success" => false, "message" => "Book not found."]);
        exit;
    }
    if ($row["stock_status"] !== "In Stock") {
        echo json_encode(["success" => false, "message" => "That book is out of stock."]);
        exit;
    }

    // if already in cart, raise it, otherwise add it
    if (isset($_SESSION["cart"][$book_id])) {
        $_SESSION["cart"][$book_id]["quantity"]++;
    } else {
        $_SESSION["cart"][$book_id] = [
            "title" => $row["title"],
            "price" => (float)$row["price"],
            "quantity" => 1
        ];
    }

    // success msg
    echo json_encode([
        "success" => true,
        "message" => "Added to cart!",
        "cart_count" => cartCount()
    ]);





// if not, add  and update, 
} elseif ($action === "update") {
    $quantity = intval($_POST["quantity"] ?? 0);

    if (!isset($_SESSION["cart"][$book_id])) {
        echo json_encode(["success" => false, "message" => "Item not in cart."]);
        exit;
    }

    if ($quantity <= 0) {
        // 0 or -0 = remove
        unset($_SESSION["cart"][$book_id]);
        echo json_encode([
            "success" => true,
            "message" => "Item removed.",
            "removed" => true,
            "cart_count" => cartCount()
        ]);
    } else {
        $_SESSION["cart"][$book_id]["quantity"] = $quantity;
        $subtotal = $_SESSION["cart"][$book_id]["price"] * $quantity;
        echo json_encode([
            "success" => true,
            "message" => "Quantity updated.",
            "removed" => false,
            "subtotal" => number_format($subtotal, 2),
            "cart_count" => cartCount()
        ]);
    }





// self explanitorym but if ye want to know.. it removes the book and updates the count.
} elseif ($action === "remove") {
    unset($_SESSION["cart"][$book_id]);
    echo json_encode([
        "success"    => true,
        "message"    => "Item removed.",
        "cart_count" => cartCount()
    ]);

    // if something else
} else {
    echo json_encode(["success" => false, "message" => "Unknown action."]);
}
?>
