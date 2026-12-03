Show source code used to add and save a Ship To Address

Answer

user will be routed to go to their account page, and if they arnt logged in they would need to make an acc. Here is the page to add an address. NOTE: i am aware it is only available to use one address, at this point i don't really find it necessary for this specific project to include another user table for addresses.

  

```php

<?php

_// weird error check_

_// ini_set('display_errors', 1);_

_// ini_set('display_startup_errors', 1);_

_// error_reporting(E_ALL);_

_// start session_

session_start();

require "db.php";

  

_// if the user isnt logged in, kick them out and send them to login_

if (!isset($_SESSION["user_id"])) {

    header("Location: login.php");

    exit;

}

  

_// grab current info to fill the form with their information they would like to see._

$user_id = $_SESSION["user_id"];

$stmt = $conn->prepare("SELECT username, email_user, address_line, city, zip_code FROM users WHERE user_id = ?");

$stmt->bind_param("i", $user_id);

$stmt->execute();

$result = $stmt->get_result();

$user = $result->fetch_assoc();

?>

  

_<!-- ================================MAIN CONTENTS================================_

                            _my user will edit their data here-->_

<!DOCTYPE html>

<html>

<head>

    <title>Edit Account - Jar of Books</title>

</head>

<body>

    <h2>Account Settings for <?php echo htmlspecialchars($_SESSION["username"]); ?>!</h2>

    _<!-- FORM -->_

    <form id="editAccountForm">

        <h3>Basic Info</h3>

        <label>Username:</label><br>

        <input type="text" id="username" value="<?php echo htmlspecialchars($user['username']); ?>"><br>

        <label>Email:</label><br>

        <input type="email" id="email" value="<?php echo htmlspecialchars($user['email_user']); ?>"><br>

  

        _<!-- Shipping address -->_

        <h3>Shipping Address</h3>

        <input type="text" id="address" placeholder="Street Address" value="<?php echo htmlspecialchars($user['address_line'] ?? ''); ?>"><br>

        <input type="text" id="city" placeholder="City" value="<?php echo htmlspecialchars($user['city'] ?? ''); ?>"><br>

        <input type="text" id="zip" placeholder="Zip Code" value="<?php echo htmlspecialchars($user['zip_code'] ?? ''); ?>"><br>

  

        _<!-- Submmit -->_

        <button type="submit">Update Account</button>

    </form>

  

    <p id="message"></p>

  

    _<!-- SEND changes -->_

    <script>

        document.getElementById("editAccountForm").addEventListener("submit", function(e) {

            e.preventDefault();

  

            _//vars_

            var username = document.getElementById("username").value;

            var email = document.getElementById("email").value;

            _// vars addr_

            var address = document.getElementById("address").value;

            var city = document.getElementById("city").value;

            var zip = document.getElementById("zip").value;

  

            var param = "username=" + encodeURIComponent(username) +

                        "&email=" + encodeURIComponent(email) +

                        "&address=" + encodeURIComponent(address) +

                        "&city=" + encodeURIComponent(city) +

                        "&zip=" + encodeURIComponent(zip);

  

            _// make request_

            var xhttp = new XMLHttpRequest();

            xhttp.onreadystatechange = function() {

                if (_this_.readyState == 4 && _this_.status == 200) {

                    var res = JSON.parse(_this_.responseText);

                    document.getElementById("message").textContent = res.message;

                }

            };

  

            _//send_

            xhttp.open("POST", "edit_acc_action.php", true);

            xhttp.setRequestHeader("Content-type", "application/x-www-form-urlencoded");

            xhttp.send(param);

        });

    </script>

</body>

</html>

```

  

the action for that page:

```php

<?php

session_start();

require "db.php";

header("Content-Type: application/json");

  

_// kick if not valid_

if (!isset($_SESSION["user_id"])) {

    echo json_encode(["message" => "Not authorized"]);

    exit;

}

  

_//vars & userID_

$user_id = $_SESSION["user_id"];

$username = trim($_POST["username"] ?? "");

$email = trim($_POST["email"] ?? "");

$address = trim($_POST["address"] ?? "");

$city = trim($_POST["city"] ?? "");

$zip = trim($_POST["zip"] ?? "");

  

_//============================Check User Entered Data================================_

  

_// check username_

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

  

_// check email, can be null_

if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {

    echo json_encode(["message" => "Invalid email format."]);

    exit;

}

if (strlen($email) > 45) {

    echo json_encode(["message" => " The Email cannot exceed 45 characters."]);

    exit;

}

  

_// check zip_

  

_// check Address & City_

  

_// check userName uniqueness_

$check = $conn->prepare("SELECT user_id FROM users WHERE username = ? AND user_id != ?");

$check->bind_param("si", $username, $user_id);

$check->execute();

$check->store_result();

if ($check->num_rows > 0) {

    echo json_encode(["message" => "That username is already taken. Try a diffrent one :)"]);

    exit;

}

  

_// update if it work_

$stmt = $conn->prepare("UPDATE users SET username = ?, email_user = ?, address_line = ?, city = ?, zip_code = ? WHERE user_id = ?");

$stmt->bind_param("sssssi", $username, $email, $address, $city, $zip, $user_id);

  

if ($stmt->execute()) {

    _//update the session username in case they changed it sucsessfully_

    $_SESSION["username"] = $username;

    echo json_encode(["message" => "Profile updated successfully!"]);

} else {

    echo json_encode(["message" => "Error updating profile."]);

}

?>

```

## 

Question 2

2

Essay

Show source code that allows user to select which Ship To address to use for an shipment

Answer

this is a bit broken in my eyes, but i am submitting knowing that i guess :) . I hope all this finds you well

```php

<?php

session_start();

require "db.php";

  

_//check_

if (!isset($_SESSION["user_id"])) {

    header("Location: login.php");

    exit;

}

  

$user_id = $_SESSION["user_id"];

$cart = $_SESSION["cart"] ?? []; _// Holds user's kart_

  

_// check if cart is empty_

if (empty($cart)) {

    header("Location: cart.php");

    exit;

}

  

_//get the user's saved address info for the dropdown_

$stmt = $conn->prepare("SELECT address_line, city, zip_code FROM users WHERE user_id = ?");

$stmt->bind_param("i", $user_id);

$stmt->execute();

$user_info = $stmt->get_result()->fetch_assoc();

  

_// get cart items_

_// SUBJECT TO CHANGE_

$ids = implode(",", array_map('intval', array_keys($cart)));

$result = $conn->query("SELECT book_id, title, price FROM books WHERE book_id IN ($ids)");

$cart_items = [];

$total = 0; _// just in case_

_//add all item data into a var_

while ($row = $result->fetch_assoc()) {

    $qty = $cart[$row["book_id"]];

    $row["quantity"] = $qty;

    $row["subtotal"] = $row["price"] * $qty;

    $total += $row["subtotal"];

    $cart_items[] = $row;

}

?>

  

<!DOCTYPE html>

<html>

<head>

    <title>Finalize Order - Jar of Books</title>

</head>

<body>

    <h2>Review Your Order</h2>

    _<!-- Item List_

    _-->_

    <h3>Items</h3>

        <?php foreach ($cart_items as $item): ?>

            <p>

                <?php echo htmlspecialchars($item["title"]); ?>

                x<?php echo $item["quantity"]; ?>

                - $<?php echo number_format($item["subtotal"], 2); ?>

            </p>

        <?php endforeach; ?>

        <p><strong>Total: $<?php echo number_format($total, 2); ?></strong></p>

  

    _<!-- Shipping, Might change, idk. we'll see..._

    _-->_

    <h3>Ship To:</h3>

        <select id="address_select">

            <?php if ($user_info["address_line"]): ?>

                <option value="saved">

                    <?php echo htmlspecialchars($user_info["address_line"] . ", " . $user_info["city"]); ?>

                </option>

            <?php else: ?>

                <option value="">No address found. Please update in Account Settings.</option>

            <?php endif; ?>

        </select>

        <p><a href="edit_acc.php">Edit Shipping Address</a></p>

  

    _<!-- Payment ?_

    _-->_

  

    _<!-- Place Order_

    _-->_

    <button id="placeOrderBtn">Place Order</button>

    <p id="message"></p>

  

    _<!-- logic, will handle the overview of the order using ajax -->_

    <script>

        document.getElementById("placeOrderBtn").addEventListener("click", function() {

            var address = document.getElementById("address_select").value;

  

            if (address === "") {

                document.getElementById("message").textContent = "Please add an address first!";

                return;

            }

  

            var xhttp = new XMLHttpRequest();

            var param = "address_confirm=" + encodeURIComponent(address);

  

            xhttp.onreadystatechange = function() {

                if (_this_.readyState == 4 && _this_.status == 200) {

                    var res = JSON.parse(_this_.responseText);

                    document.getElementById("message").textContent = res.message;

                    if (res.success) {

                        window.location.href = "order_confirm.php?order_id=" + res.order_id;

                    }

                }

            };

  

            xhttp.open("POST", "order_action.php", true);

            xhttp.setRequestHeader("Content-type", "application/x-www-form-urlencoded");

            xhttp.send("address_confirm=" + encodeURIComponent(address));

        });

    </script>

</body>

</html>

```