Question 1

Show client side source code to allow user to input necessary data to create a new account

Answer
```

<!DOCTYPE html>

<html>

<head>

    <title>Register - Jar of Books</title>

</head>

<body>

    <h2>Create an Account</h2>

  

    _<!-- form -->_

    <form id="registerForm">

        <label>Username:</label><br>

        <input type="text" name="username" id="username" required><br><br>

  

        <label>Email:</label><br>

        <input type="email" name="email" id="email"><br><br>

  

        <label>Password:</label><br>

        <input type="password" name="password" id="password" required><br><br>

  

        <button type="submit">Register</button>

    </form>

  

    _<!-- message for errors if i want -->_

    <p id="message"></p>

  

    <p>Already have an account? <a href="login.php">Login here</a></p>

  

    _<!-- logic for the form event handler -->_

    <script>

        document.getElementById("registerForm").addEventListener("submit", function(e) {

            e.preventDefault();

  

            _// pkg my userna,e email and password to send off to _action.php_

            _// will need to assign_

            const data = new FormData();

            data.append("username", document.getElementById("username").value);

            data.append("email",    document.getElementById("email").value);

            data.append("password", document.getElementById("password").value);

  

            _// the replacement to my old way back at wk 8 / 10 (i missed last week so i had to learn offline)_

            fetch("register_action.php", {

                method: "POST",

                body: data

            })

            _// find a way to add a notification for sucess or fail_

            .then(res => res.json())

            .then(res => {

                document.getElementById("message").textContent = res.message;

            });

        });

    </script>

</body>

</html>
```

  

  

## 

Question 2

2

Essay

Show server side source code to store a new user in your applications database.

Answer

```
<?php

require "db.php";

  

header("Content-Type: application/json");

  

_// grab data from sender_

$username = trim($_POST["username"] ?? "");

$email    = trim($_POST["email"]    ?? "");

$password =      $_POST["password"] ?? "";

  

_// basic checks_

if ($username === "" || $password === "") {

    echo json_encode(["message" => "Username and password are required."]);

    exit;

}

  

_// make sure username isn't taken_

$check = $conn->prepare("SELECT user_id FROM users WHERE username = ?");

$check->bind_param("s", $username);

$check->execute();

$check->store_result();

  

if ($check->num_rows > 0) {

    echo json_encode(["message" => "That username is already taken."]);

    exit;

}

  

_// hash the password before storing #seemsLikeIShouldDoThat_

$hashed = password_hash($password, PASSWORD_DEFAULT);

  

_// make user_

$stmt = $conn->prepare("INSERT INTO users (username, password, email_user) VALUES (?, ?, ?)");

$stmt->bind_param("sss", $username, $hashed, $email);

  

if ($stmt->execute()) {

    echo json_encode(["message" => "Account created! You can now login."]);

} else {

    echo json_encode(["message" => "Something went wrong. Try again."]);

}

?>
```
  

  

## 

Question 3

3

Essay

Show client side source code to allow a user to enter info necessary to login to your site.

Answer
```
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

  

            const data = new FormData();

            data.append("username", document.getElementById("username").value);

            data.append("password", document.getElementById("password").value);

  

            fetch("login_action.php", {

                method: "POST",

                body: data

            })

            .then(res => res.json())

            .then(res => {

                document.getElementById("message").textContent = res.message;

  

                _// redirect on success_

                if (res.success) {

                    window.location.href = "dashboard.php";

                }

            });

        });

    </script>

</body>

</html>
```
  

  

## 

Question 4

4

Essay

Show server side code used to verify that the user have a valid account.

Answer
```
<?php

session_start();

require "db.php";

  

header("Content-Type: application/json");

  

$username = trim($_POST["username"] ?? "");

$password =      $_POST["password"] ?? "";

  

if ($username === "" || $password === "") {

    echo json_encode(["success" => false, "message" => "Please fill in both fields."]);

    exit;

}

  

_// pull the stored hash for this username_

$stmt = $conn->prepare("SELECT user_id, password FROM users WHERE username = ?");

$stmt->bind_param("s", $username);

$stmt->execute();

$stmt->store_result();

  

if ($stmt->num_rows === 0) {

    echo json_encode(["success" => false, "message" => "Invalid username or password."]);

    exit;

}

  

$stmt->bind_result($user_id, $hashed);

$stmt->fetch();

  

_// verify the password against the stored hash, exit J.o.b if not, cant have my users doing silly stuff_

if (!password_verify($password, $hashed)) {

    echo json_encode(["success" => false, "message" => "Invalid username or password."]);

    exit;

}

  

_// password matched store user in session_

$_SESSION["user_id"]  = $user_id;

$_SESSION["username"] = $username;

  

echo json_encode(["success" => true, "message" => "Login successful!"]);

?>
```

> [!Feedback]
> Question 2: You did not sanitize data from POST variables.
> 
> Question 1: Concept correct, but you need to show code to implement it to receive full credit.
> 
> Question 2 & 4: You need to sanitize POST data more than just trim it.
> 
> Question 3: YOU are not using AJAX methods to communicate with the server.

> [!responce]
> Reguarding Q3, it isnt ajax i just figured out, but i did think it was mainly due to it doing similar things and it being cleaner, but i see you didnt want me to go use an alternative. I'll be sure to not do that for this class :) .