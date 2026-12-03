### Part 1: What are these services?

Before installing, it helps to know what each piece does on your VM:

- **Apache (`httpd`):** The **Web Server**. It listens for requests from a browser and sends back the website files3.
    
- **MySQL/MariaDB:** The **Database**. It stores all your data (users, posts, etc.) in organized tables44.
    
    +1
    
- **PHP:** The **Scripting Language**. It processes "logic" (like logging in a user) before Apache sends the final page to the browser5.
    
- **phpMyAdmin:** A **Web Interface**. It gives you a visual way to manage your MySQL database instead of using only command-line text6.
    

---

### Part 2: The Fedora Installation Guide

#### 1. Setup Apache

In Windows, you have to manually define an `SRVROOT` in `httpd.conf`7. On Fedora, the defaults are pre-configured.

- **Command:** `sudo dnf install httpd`
    
- **Start & Enable:** On Linux, you must "enable" a service so it starts automatically when the VM boots:
    
    - `sudo systemctl start httpd`
        
    - `sudo systemctl enable httpd`
        

#### 2. Setup PHP

Windows requires adding PHP to your "System Environment Variables" and adding `LoadModule` lines to Apache manually8888. Fedora does this for you.

+1

- **Command:** `sudo dnf install php php-mysqlnd` (The `php-mysqlnd` part allows PHP to talk to your database).
    
- **Apply Changes:** Restart Apache to load the new PHP module:
    
    - `sudo systemctl restart httpd`
        

#### 3. Setup MySQL (MariaDB)

The PDF uses a graphical installer for Windows9. On Fedora, the standard is MariaDB (the open-source version of MySQL).

- **Command:** `sudo dnf install mariadb-server`
    
- **Start & Enable:**
    
    - `sudo systemctl start mariadb`
        
    - `sudo systemctl enable mariadb`
        
- **Security (The Password Step):** To set your "root" password (like Step 11 in your PDF 10), run:
    
    - `sudo mysql_secure_installation`
        
    - _Follow the prompts to set a password and remove insecure default settings._
        

#### 4. Setup phpMyAdmin

Instead of downloading a ZIP and manually creating a `config.inc.php` file11111111, you can install it directly.

+1

- **Command:** `sudo dnf install phpmyadmin`
    
- **Restart Apache:** `sudo systemctl restart httpd`
    

---

### Part 3: How to Test Your Setup

Once finished, you should test each layer to ensure they are working together.

1. **Test Apache:** Open the browser in your VM and go to `http://localhost`. You should see a "Fedora Web Test Page."
    
2. **Test PHP:** Create a test file in the web root directory (`/var/www/html/` on Linux, equivalent to `htdocs` on Windows 12).
    
    - **Command:** `echo "<?php phpinfo(); ?>" | sudo tee /var/www/html/test.php`
        
    - **Check:** Go to `http://localhost/test.php`. You should see a large purple table showing PHP version details13.
        
3. **Test Database & phpMyAdmin:**
    
    - Go to `http://localhost/phpmyadmin`.
        
    - Log in with the username **root** and the password you created during the `mysql_secure_installation` step14.