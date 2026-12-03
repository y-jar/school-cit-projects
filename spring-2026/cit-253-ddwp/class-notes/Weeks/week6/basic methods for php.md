
---

# Essential PHP Methods & Functions Cheat Sheet

## 1. Database Methods (MySQLi)

These are used specifically with your `$conn` (connection) or `$result` objects.

- **`$conn->query($sql)`**: Sends your SQL string to the database to be executed.
    
- **`$conn->real_escape_string($string)`**: Cleans user input to prevent SQL injection. Essential for search boxes.
    
- **`$result->fetch_assoc()`**: Pulls the next row of data as an associative array.
    
- **`$conn->close()`**: Terminates the connection to the database server.
    

---

## 2. Variable & Data Checking

These functions help you verify what is inside your variables before you try to use them.

- **`isset($var)`**: Checks if a variable exists and is not NULL. (Commonly used with `$_GET` or `$_POST`).
    
- **`empty($var)`**: Returns true if the variable is empty (like an empty string `""` or `0`).
    
- **`var_dump($var)`**: A "debugging" tool. it prints out everything about a variable, including its type and value. Great for when your code isn't working.
    

---

## 3. String Manipulation

Since names and addresses are strings, you will use these to format your output.

- **`echo`**: Not technically a function, but the primary way to output text to the browser.
    
- **`trim($string)`**: Removes extra whitespace from the beginning and end of a string.
    
- **`strlen($string)`**: Returns the length of a string (how many characters).
    
- **`ucfirst($string)`**: Capitalizes the first letter of a string (useful for names).
    
- **`strtolower()` / `strtoupper()`**: Changes the entire string to lowercase or uppercase.
    

---

## 4. Array Functions

Since database rows are returned as arrays, these are very common.

- **`count($array)`**: Counts how many items are in an array.
    
- **`array_push()`**: Adds a new item to the end of an existing array.
    
- **`print_r($array)`**: Similar to `var_dump`, but specifically formatted to be readable for arrays.
    

---

## 5. Global "Superglobal" Arrays

These are built-in arrays that PHP populates for you automatically.

- **`$_GET`**: Contains data sent via the URL (e.g., `?search=Smith`).
    
- **`$_POST`**: Contains data sent via an HTML form (more secure than GET).
    
- **`$_SERVER`**: Contains information about the server, like the IP address or the filename of the current script.
    

---

### Pro-Tip for Obsidian:

In PHP, a **Function** is standalone (like `trim($name)`), while a **Method** belongs to an object and uses the "arrow" syntax (like `$conn->close()`).

**Would you like me to show you how to use `ucfirst()` in your table so that names are always capitalized even if they were entered in lowercase in the database?**