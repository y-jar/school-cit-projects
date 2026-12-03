<?php
// weird error check
// ini_set('display_errors', 1);
// ini_set('display_startup_errors', 1);
// error_reporting(E_ALL);
// start session
session_start();
require "db.php";

// if the user isnt logged in, kick them out and send them to login
if (!isset($_SESSION["user_id"])) {
    header("Location: login.php");
    exit;
}

// grab current info to fill the form with their information they would like to see.
$user_id = $_SESSION["user_id"];
$stmt = $conn->prepare("SELECT username, email_user, address_line, city, zip_code FROM users WHERE user_id = ?");
$stmt->bind_param("i", $user_id);
$stmt->execute();
$result = $stmt->get_result();
$user = $result->fetch_assoc();
?>

<!-- ================================MAIN CONTENTS================================ 
                            my user will edit their data here-->
<!DOCTYPE html>
<html>
<head>
    <title>Edit Account - Jar of Books</title>
</head>
<body>
    <h2 id="userAccSettingsHeader">Account Settings for <?php echo htmlspecialchars($_SESSION["username"]); ?>!</h2>
    
    <!-- FORM -->
    <form id="editAccountForm">
        <h3>Basic Info</h3>
        <label>Username:</label><br>
        <input type="text" id="username" value="<?php echo htmlspecialchars($user['username']); ?>"><br>
        
        <label>Email:</label><br>
        <input type="email" id="email" value="<?php echo htmlspecialchars($user['email_user']); ?>"><br>

        <!-- Shipping address -->
        <h3>Shipping Address</h3>
        <input type="text" id="address" placeholder="Street Address" value="<?php echo htmlspecialchars($user['address_line'] ?? ''); ?>"><br>
        <input type="text" id="city" placeholder="City" value="<?php echo htmlspecialchars($user['city'] ?? ''); ?>"><br>
        <input type="text" id="zip" placeholder="Zip Code" value="<?php echo htmlspecialchars($user['zip_code'] ?? ''); ?>"><br>

        <!-- Submmit -->
        <button type="submit">Update Account</button>
    </form>

    <p id="message"></p>

    <!-- SEND changes -->
    <script>
        document.getElementById("editAccountForm").addEventListener("submit", function(e) {
            e.preventDefault();

            //vars
            var username = document.getElementById("username").value;
            var email = document.getElementById("email").value;
            // vars addr
            var address = document.getElementById("address").value;
            var city = document.getElementById("city").value;
            var zip = document.getElementById("zip").value;

            var param = "username=" + encodeURIComponent(username) + 
                        "&email=" + encodeURIComponent(email) + 
                        "&address=" + encodeURIComponent(address) +
                        "&city=" + encodeURIComponent(city) +
                        "&zip=" + encodeURIComponent(zip);

            // make request
            var xhttp = new XMLHttpRequest();
            xhttp.onreadystatechange = function() {
                if (this.readyState == 4 && this.status == 200) {
                    var res = JSON.parse(this.responseText);
                    document.getElementById("message").textContent = res.message;
                    
                    // [update-username] only update the header if the acc update was correct
                    if (res.success) {
                        document.getElementById("userAccSettingsHeader").textContent = "Account Settings for " + username + "!";
                    }
                }
            };

            //send
            xhttp.open("POST", "edit_acc_action.php", true);
            xhttp.setRequestHeader("Content-type", "application/x-www-form-urlencoded");
            xhttp.send(param);
        });
    </script>
</body>
</html>


