**Assignment:**
![[View-Assessment-week4.png]]


### Project Statement

**Project Statement**

User-friendly online repositories can make it difficult for customers to browse, select, and purchase books in one convenient location. The goal of this project is to design and develop a simple, data-driven website that alows users to view a catalog of books and purchase them online, streamlining the book-buying experience for everyday consumers.

**Phase 1**: Creating a basic but functional e-commerce platform where users can browse through a catalog of books, search/filter books by various criteria (title, author, genre), and purchase them. The emphasis is on providing an easy-to-use interface that simplifies the process for customers.

**Phase 2**: Phase two will involve adding more advanced features such as user account management, more cart functionalities, semi real-time stock updates, and a basic order confirmation system. 

### Business Rules

**Business Rules**

- **Catalog Display:** The website must display a catalog of available books with details including title, author, price, a short description, and stock status (in or out, **PHASE two implementation**).

- **Search/Filter Capability:** Users can search or filter the book listings by title, author, or genre.

- **User Account Management:** Phase 1 will include basic prompts for creating an account or logging in before purchasing. Full user management features like viewing order history will be part of **phase two**. And all usernames are not case sensitive but all usernames are unique to each user example:
  - user: bob123 (already in the system)
  - user2: Bob123 (in the account making process)
  **Result:** user 2 will be prompted to choose a different account alias when in the account sign up screen.

- **Shopping Cart Functionality:** Users must be able to add books to a shopping cart and review the items before checking out. **Phase two:** Only one copy can be added unless multiple copies are available (stock check).

- **Total Price Calculation:** The system will calculate the total price of the cart, including applicable taxes and or maybe shipping fees.

- **Order Confirmation:** Once a purchase is completed, phase two will ensure that users receive an order confirmation. **Phase one** will include placeholders for this feature.

- **Orders vs Cart:** Users can place the same book within their personnel cart, but only the first to order may actually buy it if there is only one available.

- **Taxes & State:** To simplify the project overall, i decieded to make all valid customers  to be within Kentucky to standardize tax calculation and use US dollars as the sole currency.

- **Account Option:** I dislike it when i am forced to provide email or other data when buying things online. So when the user is prompted to check out to order they are given an option to provide an email (for website usage and or refund verification if they buy under an user account), and a option to skip and proceed to they payment section. (**Maybe Phase 2/1.5**)

### Proposed ERD

1. **Author**
- author ID (PK)
1. **Books**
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
![[book-in-a-jar-ERD-v1.png]]

### Summary

1. **Project Statement**: Clearly define phase 1 as a basic e-commerce platform with placeholders for more advanced features.
2. **Business Rules**: Focus on simplifying the rules by standardizing location, currency, and limiting scope.
3. **ERD**: Outline a simple ERD focusing on core entities like Books, Users, Orders, Cart Items, and Order Details.

*(Note i use obsidian to make all my notes and i use alot of markdown.md)*