Adding a search feature is the best way to see how PHP can take user input and change the "Order" ($sql) sent to the database on the fly.

To do this, we add a simple HTML `<form>` and use a `WHERE` clause in our SQL.

---

### The "Search" Logic Breakdown

1. **The Form**: We use an `<input>` box. When the user clicks "Search," the text is sent to the URL (e.g., `index.php?search=Smith`).
    
2. **The PHP Check**: We use `isset($_GET['search'])` to see if the user actually typed something.
    
3. **The Wildcard (`%`)**: We use the `LIKE` operator in SQL with `%` signs. This allows for partial matches (e.g., searching "Smi" will find "Smith").
    

---

### The Code

PHP

```php
<!DOCTYPE html>
<html>
<body>
  <h1>Contact Search</h1>

  <form method="GET" action="">
    <input type="text" name="search" placeholder="Enter last name..." 
           value="<?php echo isset($_GET['search']) ? $_GET['search'] : ''; ?>">
    <button type="submit">Search</button>
    <a href="?">Clear</a>
  </form>

  <br>

  <?php
    $servername = "localhost";
    $username = "root";
    $password = "Yiniln*8";
    $dbname = "pjones0297"; 

    $conn = new mysqli($servername, $username, $password, $dbname);

    if ($conn->connect_error) {
        die("Connection failed: " . $conn->connect_error);
    }

    // 2. Build the SQL based on Search Input
    $sql = "SELECT c.name_last, c.name_first, s.state_name 
            FROM contact c
            JOIN state_demo s ON c.state = s.state_code";

    if (isset($_GET['search']) && !empty($_GET['search'])) {
        $searchTerm = $conn->real_escape_string($_GET['search']); // Security: prevents basic SQL injection
        $sql .= " WHERE c.name_last LIKE '%$searchTerm%'";
    }

    $sql .= " ORDER BY c.name_last ASC";

    // 3. Execute and Display
    $result = $conn->query($sql);

    if ($result->num_rows > 0) {
        echo "<h3>Results:</h3>";
        while($row = $result->fetch_assoc()) {
            echo "Name: " . $row["name_last"] . ", " . $row["name_first"] . 
                 " | State: " . $row["state_name"] . "<br>";
        }
    } else {
        echo "No contacts found matching that name.";
    }

    $conn->close();
  ?>
</body>
</html>
```

---

### New Concepts:

- **`$_GET['search']`**: This is a **Superglobal**. PHP automatically puts any data from the URL bar into this array. If your URL is `page.php?search=Bob`, then `$_GET['search']` is `"Bob"`.
    
- **`$conn->real_escape_string()`**: This is a **Security Method**. It cleans the user's input so they can't type malicious SQL code (like `'; DROP TABLE contact;`) into your search box to break your database.
    
- **`$sql .= "..."`**: The **Concatenation Assignment**. It means "Take what is already in `$sql` and add this extra text to the end of it." We use this to build the query piece by piece.
    
- **`LIKE` and `%`**: In SQL, `LIKE '%sm%'` means "Find any text that contains 'sm' anywhere inside it."
    
