### here is the code for the contactlist page

```php

```


---

# PHP & MySQLi Database Integration Guide

## 1. The Connection Phase

This section establishes the "handshake" between your PHP script and the MariaDB/MySQL server.

PHP

```
$servername = "localhost";
$username   = "root";
$password   = "Yiniln*8";
$dbname     = "pjones0297"; 

// Create connection
$conn = new mysqli($servername, $username, $password, $dbname);
```

### Key Terms:

- **`$conn`**: A **Variable** acting as an **Object**. It holds the active connection. Think of it as the open phone line to the server.
    
- **`new mysqli()`**: A **Constructor**. It initializes a new connection instance using your credentials.
    
- **`$dbname`**: It is vital to include this in the constructor so PHP knows exactly which database to enter upon connecting.
    

---

## 2. The SQL Query (The Instructions)

The `$sql` variable is just a **String**. It holds the "Order" you are about to send to the kitchen (the Database).

SQL

```
SELECT c.name_last, c.name_first, s.state_name 
FROM contact c
JOIN state_demo s ON c.state = s.state_code
ORDER BY c.name_last ASC
```

### Breaking down the Query:

- **`SELECT ...`**: Tells the database exactly which columns to return.
    
- **`c` and `s`**: These are **Aliases**. Instead of typing `contact.name_last` every time, we tell SQL: "Let's just call `contact` 'c' for this query."
    
- **`JOIN ... ON`**: This links the tables. It says: "Match the row in the `contact` table to the row in `state_demo` where the state codes are identical."
    
- **`ORDER BY ... ASC`**: Handles the alphabetical sorting (**Ascending** A-Z).
    

---

## 3. The Execution & Results

Once the instructions are ready, we send them and handle the "Result Set."

PHP

```
$result = $conn->query($sql);
```

### Methods & Properties:

- **`$conn->query($sql)`**: This **Method** sends the string to the server. It returns a **Result Object** (stored in `$result`).
    
- **`$result->num_rows`**: A **Property** that counts how many records were found. Use this to avoid errors if the table is empty.
    
- **`$result->fetch_assoc()`**:
    
    - **Fetch**: Grab the next available row.
        
    - **Assoc (Associative)**: Turn that row into an array where the "Keys" are the column names.
        
    - _Example:_ `$row['name_last']` gives you "Smith".
        

---

## 4. The Loop (Displaying Data)

Since we usually have more than one contact, we use a `while` loop to process them one by one.

PHP

```
while($row = $result->fetch_assoc()) {
    echo "Name: " . $row["name_last"] . ", " . $row["name_first"] . " | State: " . $row["state_name"] . "<br>";
}
```

### Logic Flow:

1. The `while` loop asks: "Is there a row available?"
    
2. If **Yes**, it assigns that row to `$row` and runs the code inside `{ }`.
    
3. The `.` (Dot) is the **Concatenator**. It glues the static text (like `"Name: "`) to the dynamic database data.
    
4. Once the last row is reached, `fetch_assoc()` returns `null`, and the loop automatically stops.
    

---

## 5. Security & Cleanup

- **`$conn->close()`**: Always hang up the phone. It prevents your server from having too many "idle" connections open at once.
    
- **Variable Naming**: You can name `$sql` or `$result` whatever you want (e.g., `$myCommand` or `$data`), but using standard names makes your code readable to other developers.


