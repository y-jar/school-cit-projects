<?php
session_start();
require "db.php"; // why am i keep forgetting this??

// boot them out if not logged in
if (!isset($_SESSION["user_id"])) {
    header("Location: login.php");
    exit;
}

// vars, and add the total via a for each within $cart["quantity"]
$cart  = $_SESSION["cart"] ?? [];
$total = 0.0;
foreach ($cart as $item) {
    $total += $item["price"] * $item["quantity"];
}
?>

<!DOCTYPE html>
<html>
<head>
    <title>Jar of Books</title>
</head>
<body>
    <h1><?php echo htmlspecialchars($_SESSION["username"]); ?>'s Cart</h1>
    <a href="dashboard.php">← Back to Browsing</a><br> <!-- keep forgetting to use BRs -->
    
    <hr>

    <!-- if empty, ill show a link to the dashbord, else show the items in a for each
     will have div[cart-items] & div[cartrow], inside will have these options: updateQty, removeItem
     and it wull show the total. 
     next it will show the total for all books within the cartitems div, and then show the checkout -->
    <?php if (empty($cart)): ?>
        <p>Your cart is empty! <a href="dashboard.php">Browse books</a></p>

    <?php else: ?>
        <div id="cart-items">
            <!-- each iteration of an item in the cart will be shown options like:
             remove, add / minus, and show the total -->
            <?php foreach ($cart as $book_id => $item): ?>
                <div id="cart-row-<?php echo $book_id; ?>">
                    <!-- title -->
                    <strong><?php echo htmlspecialchars($item["title"]); ?></strong><br>
                    $<?php echo number_format($item["price"], 2); ?> each<br>

                    <!-- update quantity -->
                    Qty:
                    <!-- minus -->
                    <button onclick="updateQty(<?php echo $book_id; ?>, -1)">-</button>
                    <span id="qty-<?php echo $book_id; ?>"><?php echo $item["quantity"]; ?></span>
                    <!-- add -->
                    <button onclick="updateQty(<?php echo $book_id; ?>, 1)">+</button>

                    <!-- remove item -->
                    <button onclick="removeItem(<?php echo $book_id; ?>)">Remove</button>

                    <!-- the subtotal -->
                    Subtotal: $<span id="sub-<?php echo $book_id; ?>"><?php echo number_format($item["price"] * $item["quantity"], 2); ?></span>
                    <!-- message -->
                    <br><span id="msg-<?php echo $book_id; ?>" style="color:green;"></span>
                </div>
                <hr>
            <?php endforeach; ?>
        </div>

        <h3>Total: $<span id="cart-total"><?php echo number_format($total, 2); ?></span></h3>
        
        <a href="order_page.php"><button>Proceed to Checkout</button></a>
    <?php endif; ?>
    
    <!-- the script: -->
    <script>
        // re calc total
        function recalcTotal() {
            // vars [subs, total]
            var subs = document.querySelectorAll("[id^='sub-']");
            var total = 0;

            // for each sub in subs add to total
            subs.forEach(function(sub){
                total += parseFloat(sub.textContent)
            });

            // update cart total
            document.getElementById("cart-total").textContent = total.toFixed(2);
        }


        // update the quantity [used by user when clicked in the "cart-items" menu]
        function updateQty(bookId, modify) {
            // vars [qtyEl, newQty]
            var qtyEl = document.getElementById("qty-" + bookId);
            var newQty = parseInt(qtyEl.textContent) + modify;
            if (newQty < 0) return; // dont go below 0

            // request
            var xhttp = new XMLHttpRequest();
            xhttp.onreadystatechange = function() {
                if (this.readyState == 4 && this.status == 200) {
                    // var
                    var res = JSON.parse(this.responseText);

                    // if success, and removed: remove the div, and 
                    if (res.success) {
                        if (res.removed) {
                            // pull the row
                            var row = document.getElementById("cart-row-" + bookId);
                            row.remove();
                            recalcTotal();

                            // if cart is now empty, show empty message
                            if (document.querySelectorAll("[id^='cart-row-']").length === 0) {
                                document.getElementById("cart-items").innerHTML = 
                                    "<p>Your cart is empty! <a href='dashboard.php'>Browse books</a></p>";
                                document.getElementById("cart-total").textContent = "0.00";
                            }
                        } else {
                            // do the thing julie!
                            qtyEl.textContent = newQty;
                            document.getElementById("sub-" + bookId).textContent = res.subtotal;
                            recalcTotal();
                        }
                    } // check to remove and such
                } // end of ready check
            };

            // send
            xhttp.open("POST", "cart_action.php", true);
            xhttp.setRequestHeader("Content-type", "application/x-www-form-urlencoded");
            xhttp.send("action=update&book_id=" + bookId + "&quantity=" + newQty);
        }


        // remove an item :O [used by user when clicked in the "cart-items" menu]
        function removeItem(bookId) {
            // request
            var xhttp = new XMLHttpRequest();
            xhttp.onreadystatechange = function() {
                if (this.readyState == 4 && this.status == 200) {
                    // var
                    var res = JSON.parse(this.responseText);

                    // if success: remove row
                    if (res.success) {
                        document.getElementById("cart-row-" + bookId).remove();
                        recalcTotal();

                        //  check if empty
                        if (document.querySelectorAll("[id^='cart-row-']").length === 0) {
                            document.getElementById("cart-items").innerHTML = 
                                "<p>Your cart is empty! <a href='dashboard.php'>Browse books</a></p>";
                            document.getElementById("cart-total").textContent = "0.00";
                        }
                    }
                }
            };

            // send
            xhttp.open("POST", "cart_action.php", true);
            xhttp.setRequestHeader("Content-type", "application/x-www-form-urlencoded");
            xhttp.send("action=remove&book_id=" + bookId);
        }
    </script>

</body>
</html>
