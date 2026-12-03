
---

## 🗂️ Database Project Summary

### 1. Table Definitions & Roles

#### **Table: `state_demo` (The Master List)**

This is a **Reference Table** (or Lookup Table). Its sole purpose is to act as the "Source of Truth" for valid geographic locations.

- **`state_code` (char 2):** The unique identifier (Primary Key). It uses exactly 2 characters (e.g., 'KY').
    
- **`state_name` (char 15):** The full name of the state.
    
- **Why it exists:** It prevents typos in other tables. You cannot enter a state in the `contact` table unless it exists here first.
    

#### **Table: `contact` (The Directory)**

This is a **Data Table** that stores personal or professional information.

- **`contact_id` (bigint):** A large number used as the Primary Key. Using `AUTO_INCREMENT` ensures every person gets a unique ID automatically.
    
- **`state` (char 2):** This is the **Foreign Key**. It links back to `state_demo`.
    
- **`varchar` vs `char`:** Most fields use `varchar` (variable character), which saves space if a name is short. `char` is used for fixed lengths like state codes or zip codes.
    

#### **Table: `sku` (The Inventory)**

This table manages products. **SKU** stands for **Stock Keeping Unit**.

- **What is a SKU?** It is a unique code used by businesses to track internally which item is which. Unlike a Universal Product Code (UPC/Barcode) which is the same everywhere, a SKU is unique to _your_ business.
    
- **`sku_code` (char 40):** The unique ID for the product (Primary Key).
    
- **`wt` & `wt_uom`:** "Weight" and "Weight Unit of Measure" (e.g., 5.00 lbs).
    
- **`list_price` (decimal 10,4):** Stores the price. The `decimal` type is used instead of `float` because it is mathematically precise for money.
    
- **Compound Index:** An index on `desc_1` and `desc_2` together. This makes searching for products by their descriptions much faster without requiring the descriptions to be unique.
    

---

### 2. Key Database Concepts

| **Concept**     | **Plain English Explanation**                                                                |
| --------------- | -------------------------------------------------------------------------------------------- |
| **Primary Key** | The "ID Card" of a row. No two rows can have the same one.                                   |
| **Foreign Key** | A "Link." It ensures a value in one table must match a value in a master table.              |
| **InnoDB**      | The "Engine" of the table. It is required for Foreign Keys and provides better data safety.  |
| **DDL**         | "Data Definition Language." The `CREATE` and `ALTER` code used to build the structure.       |
| **DML**         | "Data Manipulation Language." The `INSERT` and `UPDATE` code used to handle the actual data. |

---

### 3. Essential Operations Checklist

#### **To Rename a Table**

Use the **Operations** tab in phpMyAdmin or the command:

`RENAME TABLE old_name TO new_name;`

#### **To Export for Backups**

- **Full Backup:** Export tab -> Quick Method (includes structure + data).
    
- **Template Only:** Export tab -> Custom Method -> Set "Dump Table" to **Structure** only.
    

#### **Handling Syntax Errors**

- Use **Backticks** (`` ` ``) for table and column names: `` SELECT `name` FROM `contact` ``.
    
- Use **Single Quotes** (`'`) for data values: `WHERE state = 'KY'`.
    

---

### 4. Visualizing the Relationship

The link between your tables looks like this:

- **One** state (`state_demo`) can be assigned to **Many** people (`contact`).
    
- The green line in your "Designer" view represents the **Constraint** that keeps this data synchronized.
    
