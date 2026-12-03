![[Pasted image 20260220142257.png]]
### Project Statement v2

**Project Statement**

User-friendly online repositories can make it difficult for customers to browse, select, and purchase books in one convenient location. The goal of this project is to design and develop a simple (But focused), data-driven website that allows users to view a catalog of books and purchase them online, streamlining the book-buying experience for everyday consumers who visit these sites for avoiding clutter.

**Phase 1**: Creating a basic but functional e-commerce platform where users can browse through a catalog of books within the database, search/filter books by various criteria (title, author, genre), and purchase them by adding them to the cart. The emphasis is on providing an easy-to-use interface that simplifies the process for customers while not being huge on special features like complex account management.

**Phase 2**: Phase two will involve adding more advanced features such as user account management, more cart functionalities, semi real-time stock updates, and a basic order confirmation system.  **Not in the Class**

### Business Rules V4

**Business Rules**

- **Catalog Display:** The website must display a catalog of available books with details including title, author, price, a short description, 
	- and stock status (in or out, **PHASE two implementation**).

- **Search/Filter Capability:** Users can search or filter the book listings by title, author, or genre.

- **Sort in Page within the Library Browse:** The main page where users will just browse books would be through the browse section, it is sorted through a subject based menu system for optimal searching for users with a distinct need, but doesn't know what specifically.

- **User Account Management:** Phase 1 will include basic prompts for creating an account or logging in before purchasing. Full user management features like viewing order history will not be in this class. And all usernames are not case sensitive but all usernames are unique to each user example:
  - user: bob123 (already in the system)
  - user2: Bob123 (in the account making process)
  **Result:** user 2 will be prompted to choose a different account alias when in the account sign up screen.

- **Shopping Cart Functionality:** Users must be able to add books to a shopping cart and review the items before checking out. 

- **Total Price Calculation:** The system will calculate the total price of the cart, including applicable taxes and or maybe shipping fees within state.

- **Order Confirmation:** Once a purchase is completed, phase two will ensure that users receive an order confirmation. **Phase one** will include placeholders for this feature.

- **Orders vs Cart:** Users can place the same book within their personnel cart, but only the first to order may actually buy it if there is only one available. and when buying, it is not indepth, it will only show a "you bought it!" pop up

- **Taxes & State:** To simplify the project overall, i decided to make all valid customers  to be within Kentucky to standardize tax calculation and use US dollars as the sole currency.

- **Account Option:** this is only as a way to input a email and or username and pass

### Proposed ERD Phase 1

1. **Author**
	- author ID (PK)
	- authorName
	- authorContactEmail
	- authorContactPhone
2. **Books**
   - Book ID (PK)
   - Title
   - Author
   - Date Published
   - Price
   - Description
   - Genre
   - Stock Status
1. **Users**
   - User ID (PK)
   - Username
   - Password
   - Email
3. **Orders**
   - Order ID (PK)
   - User ID (FK from Users table)
4. **Cart Items**
   - Cart Item ID (PK)
   - Book ID (FK from Books table)
   - Cart Quantity
1. **Order Details**
   - Order Detail ID (PK)
   - Order ID (FK from Orders)
   - Book ID (FK from Books)
   - Order Quantity

**ERD**
![[Pasted image 20260309230056.png]]

### Summary

1. **Project Statement**: Clearly define phase 1 as a basic e-commerce platform with placeholders for more advanced features.
2. **Business Rules**: Focus on simplifying the rules by standardizing location, currency, and limiting scope.
3. **ERD**: Outline a simple ERD focusing on core entities like Books, Users, Orders, Cart Items, and Order Details.

*(Note i use obsidian to make all my notes and i use alot of markdown.md)*