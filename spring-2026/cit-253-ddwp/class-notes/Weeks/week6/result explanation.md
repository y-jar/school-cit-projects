

---

# Understanding the MySQLi Result Object

When you run `$result = $conn->query($sql);`, the variable `$result` isn't a list of names yet. It is an **Object** that contains the entire "package" of data sent by the database. To get the data out, you use **Properties** (data about the result) and **Methods** (actions you perform on the result).

---

## 1. `num_rows` (The Property)

**Think of it as: The Counter.**

`num_rows` is a property that tells you exactly how many records (rows) the database found. It is an integer (a whole number).

- **Purpose:** To check if there is actually any data to display before you start building your table.
    
- **Syntax:** `$result->num_rows`
    
- **Common Use:**
    
    PHP
    
    ```
    if ($result->num_rows > 0) {
        // Safe to start a loop
    } else {
        echo "Nothing found!";
    }
    ```
    

---

## 2. `fetch_assoc()` (The Method)

**Think of it as: The Row Grabber.**

`fetch_assoc` stands for **"Fetch Associative Array."** It is a function that reaches into the result package and pulls out the "next" row.

- **How it works:**
    
    1. It grabs the **current row**.
        
    2. It converts that row into an **Associative Array** (where the keys are your column names).
        
    3. It moves the "pointer" to the **next row** in the list.
        
- **The Return Value:** It returns the array of data. If there are no rows left, it returns `null` (which stops a `while` loop).
    

### Why "Associative"?

In a standard array, you access items by number: `$row[0]`.

In an **Associative** array, you access them by name: `$row['name_last']`. This is much easier for humans to read and maintain.

---

## 3. The Relationship (The Library Analogy)

Imagine you go to a Library (the Database) and ask for books by "Stephen King" (the SQL Query). The Librarian brings out a cart (the `$result` object).

- **`num_rows`** is the Librarian counting the books on the cart and saying: _"I found 10 books for you."_
    
- **`fetch_assoc()`** is you picking up **one book at a time**, looking at the cover, and reading the title. Every time you call the method, you pick up the _next_ book until the cart is empty.
    

### Why we use them together:

We use `num_rows` to make sure we aren't looking at an empty cart, and we use `fetch_assoc()` inside a `while` loop to process every book on that cart one by one.

---
