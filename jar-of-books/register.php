<!DOCTYPE html>
<html>
<head>
    <title>Register - Jar of Books</title>
</head>
<body>
    <h2>Create an Account</h2>

    <!-- form -->
    <form id="registerForm">
        <label>Username:</label><br>
        <input type="text" name="username" id="username" required><br><br>

        <label>Email:</label><br>
        <input type="email" name="email" id="email"><br><br>

        <label>Password:</label><br>
        <input type="password" name="password" id="password" required><br><br>

        <button type="submit">Register</button>
    </form>

    <!-- message for errors if i want -->
    <p id="message"></p>

    <p>Already have an account? <a href="login.php">Login here</a></p>

    <!-- logic for the form event handler -->
     <!-- REVISION -->
    <script>
        document.getElementById("registerForm").addEventListener("submit", function(e) {
            e.preventDefault();


            // collect form data
            var username = document.getElementById("username").value;
            var email = document.getElementById("email").value;
            var password = document.getElementById("password").value;
            var param = "username=" + encodeURIComponent(username) + 
                        "&email=" + encodeURIComponent(email) + 
                        "&password=" + encodeURIComponent(password);
 
            // create XMLHttpRequest obj
            var xhttp = new XMLHttpRequest();
            
            xhttp.onreadystatechange = function() {
                if (this.readyState == 4 && this.status == 200) {
                    var res = JSON.parse(this.responseText);
                    
                    // success or error
                    document.getElementById("message").textContent = res.message;
                    
                    // redirect if successful
                    if (res.success) {
                        setTimeout(() => {
                            window.location.href = "login.php";
                        }, 2000);
                    }
                }
            };
            
            // send
            xhttp.open("POST", "register_action.php", true);
            xhttp.setRequestHeader("Content-type", "application/x-www-form-urlencoded");
            xhttp.send(param);
        });
    </script>
</body>
</html>
