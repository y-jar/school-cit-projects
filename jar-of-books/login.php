<!DOCTYPE html>
<html>
<head>
    <title>Login - Jar of Books</title>
</head>
<body>
    <h2>Login</h2>

    <form id="loginForm">
        <label>Username:</label><br>
        <input type="text" name="username" id="username" required><br><br>

        <label>Password:</label><br>
        <input type="password" name="password" id="password" required><br><br>

        <button type="submit">Login</button>
    </form>

    <p id="message"></p>

    <p>No account yet? <a href="register.php">Register here</a></p>

    <script>
        document.getElementById("loginForm").addEventListener("submit", function(e) {
            e.preventDefault();

            // Collect data
            var username = document.getElementById("username").value;
            var password = document.getElementById("password").value;
            var param = "username=" + encodeURIComponent(username) + 
                        "&password=" + encodeURIComponent(password);
 
            // create obj
            var xhttp = new XMLHttpRequest();
            
            xhttp.onreadystatechange = function() {
                if (this.readyState == 4 && this.status == 200) {
                    var res = JSON.parse(this.responseText);
                    
                    // success or error
                    document.getElementById("message").textContent = res.message;
 
                    // redirect on success
                    if (res.success) {
                        window.location.href = "dashboard.php";
                    }
                }
            };
            
            xhttp.open("POST", "login_action.php", true);
            xhttp.setRequestHeader("Content-type", "application/x-www-form-urlencoded");
            xhttp.send(param);
        });
    </script>
</body>
</html>
