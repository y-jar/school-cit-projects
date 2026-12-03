<!-- This page is what will hold all the books to add to the locally stored cart.  -->

<?php
session_start();

// boot them out if not logged in
if (!isset($_SESSION["user_id"])) {
    header("Location: login.php");
    exit;
}
require "db.php"; // forgot to add this haha, was wondering why the books wernt showing
// fetch all books and place in $books :P
$result = $conn->query("
    SELECT b.book_id, b.title, b.price, b.stock_status, a.first_name, a.last_name
    FROM books b
    LEFT JOIN authors a ON b.author_id = a.author_id
    ORDER BY a.last_name ASC
");
$books = $result->fetch_all(MYSQLI_ASSOC);
?>


<!-- Doc -->
<!DOCTYPE html>
<html>
<head>
    <title>Dashboard - Jar of Books</title>
</head>
<body>
    

    <h1>Jar Of Books</h1>
    <p>Welcome, <?php echo htmlspecialchars($_SESSION["username"]); ?>!</p>
    <p>You are logged in.</p>

    <!-- ==================NAV======================== -->

    <!-- nav will show the cart count, edit acccount page, and logout page -->
    <nav>
        <!-- Cart -->
        <a href="cart.php"> View Cart
            <?php 
                $cartCount = 0;
                
                if (!empty($_SESSION["cart"])) {
                    // add number of items in cart..
                    foreach ($_SESSION["cart"] as $item) {
                        $cartCount += $item["quantity"];
                    }
                } else {
                    // start the cart anyway
                    if (!isset($_SESSION["cart"])) {
                        $_SESSION["cart"] = [];
                    }   
                }
                // if cart count is up, it will update.
                if ($cartCount > 0) echo "(" . $cartCount . ")";
            ?>
        </a><br>
        
        <!-- Account stuff -->
        <a href="edit_acc.php">Edit ur Account</a><br>
        <a href="logout.php">Logout</a>
    </nav>


    <hr>
    <h2>Book Catalog</h2>

    <!-- ===============Book list=================== -->

    <!-- if statement to house the book loop [displays my books!] -->
    <?php if (empty($books)): ?>
        <p>Sorry but it Seems our catalog has ran away! | Check another time!</p>
    <?php else: ?>
        <!-- loop to display all books! -->
        <?php foreach ($books as $book): ?>
            <!-- basic div to hold the info [
                title, author-names, price, stock-status[/w button for cart]] -->
            <div id="book-<?php echo $book["book_id"]; ?>"
                style="margin-bottom: 20px;">

                <!-- title -->
                <?php if ($book["title"]): ?>
                    <strong>
                        <?php echo htmlspecialchars($book["title"],ENT_QUOTES, 'UTF-8'); ?>
                    </strong><br>
                <?php endif ?>

                <!-- author -->
                <?php if ($book["first_name"]): ?>
                    <small>by <?php echo htmlspecialchars(
                        $book["first_name"] . " " . $book["last_name"]); ?>
                    </small><br>
                <?php endif ?>

                <!-- price -->
                <small><?php echo number_format($book["price"], 2); ?></small><br>

                <!-- stock & add to cart button -->
                <small><?php echo htmlspecialchars(
                    $book["stock_status"]); ?>
                </small><br>
                <?php if ($book["stock_status"] === "In Stock"): ?>
                    <!-- button -->
                    <button onclick="addToCart(<?php echo $book['book_id'] ?>, this)"
                    >Add to Cart</button>
                    <span id="msg-<?php echo $book['book_id'] ?>" 
                        style="color: green; margin-left: 8px;"></span>
                <?php else: ?>
                    <!-- if my book isnt in stock -->
                    <button disabled>Out of Stock</button>
                <?php endif; ?>
            </div>
        <?php endforeach; ?>
    <?php endif; ?>

    <!-- ====================Scripts========================= -->

    <!-- Script to handle the interactions from my user -->
    <script>
        // add to cart
        function addToCart(bookId, btn){
            // turn off button so the user wont mess up anything
            btn.disabled = true;

            // ajax request and handler stuff
            var xhttp = new XMLHttpRequest();
            xhttp.onreadystatechange = function() {
                if (this.readyState == 4 && this.status == 200) {
                    var res = JSON.parse(this.responseText);
                    var msg = document.getElementById("msg-" + bookId);
                    msg.textContent = res.message;

                    if (res.success) {
                        // update the cart count
                        updateCartCount(res.cart_count);
                    }

                    // turn on the button after a sec
                    setTimeout(function() { btn.disabled = false;}, 800);
                }
            };

            // i forgot this./... wow
            xhttp.open("POST", "cart_action.php", true);
            xhttp.setRequestHeader("Content-type", "application/x-www-form-urlencoded");
            xhttp.send("action=add&book_id=" + encodeURIComponent(bookId)); 
            // NOTE for future*, [action=add] and [book_id=" + encodeURIComponent(bookId)] will be used
            // to check in order to add to the cart
        } // end of addtocart

        // update the cart count when adding books.
        function updateCartCount(count) {
            var cartLink = document.querySelector("nav a[href='cart.php']");
            cartLink.textContent = count > 0 ? "View Cart ("+count+")" 
                : "View Cart";
        }
    </script>


</body>
</html>
