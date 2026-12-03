This is the "complete" way to build a header. Since this file is meant to be included at the very top of your other scripts, it should contain the standard HTML setup tags (`DOCTYPE`, `meta`, `title`) so you don't have to repeat them on every page.

Here is the full version for your Obsidian notes.

### File: `header.php`

PHP

```
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My VM Manager</title>
    <style>
      body { 
        font-family: sans-serif; 
        background-color: #f0f2f5; /* Light grey background */
        display: flex; 
        flex-direction: column; 
        align-items: center; 
        padding: 20px;
      }
      .island {
        background-color: white;
        padding: 30px;
        border-radius: 20px; /* Rounded corners */
        box-shadow: 0 4px 6px rgba(0,0,0,0.1); /* Soft shadow */
        max-width: 600px;
        width: 100%;
        text-align: center;
      }
      .nav-box {
        display: inline-block;
        background-color: #e7f3ff;
        color: #007bff;
        padding: 15px 25px;
        margin: 10px;
        border-radius: 12px;
        text-decoration: none;
        font-weight: bold;
        transition: 0.3s;
      }
      .nav-box:hover {
        background-color: #007bff;
        color: white;
      }

      /* Simple table styling to match the island look */
      table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 20px;
      }
      th, td {
        padding: 12px;
        border-bottom: 1px solid #eee;
        text-align: left;
      }
    </style>
</head>
<body>

<div class="island">
  <h1>My VM Manager</h1>
  <nav>
    <a href="index.php" class="nav-box">Home</a>
    <a href="contactlist.php" class="nav-box">View Contacts</a>
    <a href="phprog1.php" class="nav-box">P_H_DESCRIPTION</a> 
    <a href="state-page.html" class="nav-box">State Page</a> 
  </nav>
</div>

<br>
```

---

### How to use this in your other files:

Now, your other files (like `contactlist.php`) become much cleaner. You don't need to write any HTML head tags. You just "summon" the header.

**Example `contactlist.php`:**

PHP

```
<?php include 'header.php'; ?>

<div class="island">
    <h2>Contact List</h2>
    <?php
        // Your Database Connection and Table Logic go here
    ?>
</div>

</body>
</html>
```

### Important Note:

- **The "Unclosed" Tags**: You'll notice `header.php` ends with `<body>` and a `<div>`. It does **not** close them. This is intentional! You want those tags to stay "open" so that the content in your `index.php` or `contactlist.php` sits inside them.
    
- **File Paths**: Since you are using a VM, ensure `header.php` is in the same folder as your other files (usually `/var/www/html/`).
    

**Would you like me to show you how to create the `db_connect.php` file now, so you can just `include` your database connection too?**