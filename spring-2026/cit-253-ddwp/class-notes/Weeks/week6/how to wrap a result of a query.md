
---

# Tutorial: Displaying PHP Data in HTML Tables

To organize data cleanly, we use the HTML `<table>` element. The PHP `while` loop is used to generate a new table row (`<tr>`) for every record found in the database.

## 1. The HTML Table Structure

A standard table consists of three main parts:

1. **`<table>`**: The container.
    
2. **`<tr>` (Table Row)**: A horizontal row.
    
3. **`<th>` (Table Header)** or **`<td>` (Table Data)**: The individual cells.
    

### Basic Workflow

- **Outside the Loop**: Print the opening `<table>` tag and the header row.
    
- **Inside the Loop**: Print the `<tr>` and `<td>` tags for each record.
    
- **After the Loop**: Print the closing `</table>` tag.
    

---

## 2. Implementation Code

This script uses the simplest HTML table attributes (`border="1"`) to provide structure without needing a CSS file.

PHP

```php
<!DOCTYPE html>
<html>
<body>
  <h1>Contact Records</h1>

  <?php
    // --- DATABASE CONNECTION ---
    $conn = new mysqli("localhost", "root", "Yiniln*8", "pjones0297");

    if ($conn->connect_error) {
        die("Connection failed: " . $conn->connect_error);
    }

    // --- DATA FETCHING ---
    $sql = "SELECT c.name_last, c.name_first, s.state_name 
            FROM contact c
            JOIN state_demo s ON c.state = s.state_code
            ORDER BY c.name_last ASC";
            
    $result = $conn->query($sql);

    // --- DATA DISPLAY ---
    if ($result->num_rows > 0) {
        // Step 1: Start the table and create the header row
        echo '<table border="1" cellpadding="5" cellspacing="0">';
        echo '<tr>
                <th>Last Name</th>
                <th>First Name</th>
                <th>State</th>
              </tr>';

        // Step 2: Loop through results and create a row for each contact
        while($row = $result->fetch_assoc()) {
            echo "<tr>";
                echo "<td>" . $row["name_last"] . "</td>";
                echo "<td>" . $row["name_first"] . "</td>";
                echo "<td>" . $row["state_name"] . "</td>";
            echo "</tr>";
        }

        // Step 3: Close the table
        echo "</table>";
    } else {
        echo "No records found.";
    }

    $conn->close();
  ?>

</body>
</html>
```

---

## 3. Key Concepts

### PHP within HTML Elements

In the code above, the PHP `echo` statement is literally writing the HTML tags. When the server processes this, it looks like this to your browser:

- **PHP sees:** `echo "<td>" . $row["name_last"] . "</td>";`
    
- **Browser receives:** `<td>Smith</td>`
    

### Using "Double" vs "Single" Quotes

In PHP, if you use double quotes (`" "`) for the `echo`, you can easily use single quotes (`' '`) for HTML attributes like `border='1'`. This prevents the code from "breaking" early.

### The Nested Loop Logic

It is critical to put the `<tr>` tags **inside** the `while` loop. If you put them outside, all your data will be crammed into a single row, breaking the table format.

---
