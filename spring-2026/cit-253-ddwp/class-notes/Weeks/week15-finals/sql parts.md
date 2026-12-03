books uploads
```sql
-- --------------------------------------------------------
-- Sample Data for Jar of Books
-- Run this AFTER your main schema is already created
-- --------------------------------------------------------

-- Authors
INSERT INTO `authors` (`first_name`, `last_name`, `author_email`) VALUES
('Frank',     'Herbert',   'fherbert@books.com'),
('George',    'Orwell',    'gorwell@books.com'),
('J.R.R.',    'Tolkien',   'tolkien@books.com'),
('Harper',    'Lee',       'hlee@books.com'),
('F. Scott',  'Fitzgerald','fscott@books.com'),
('Douglas',   'Adams',     'dadams@books.com');

-- Genres
INSERT INTO `genres` (`genre_name`) VALUES
('Science Fiction'),
('Dystopian'),
('Fantasy'),
('Classic'),
('Comedy');

-- Books
-- author_id matches the order inserted above (Frank Herbert = 1, Orwell = 2, etc.)
INSERT INTO `books` (`author_id`, `title`, `date_published`, `price`, `description`, `stock_status`) VALUES
(1, 'Dune',                                '1965-08-01', 14.99, 'A desert planet, a chosen one, and a spice worth dying for.', 'In Stock'),
(2, '1984',                                '1949-06-08',  9.99, 'Big Brother is watching. A chilling look at totalitarianism.', 'In Stock'),
(3, 'The Fellowship of the Ring',          '1954-07-29', 12.99, 'A hobbit leaves home and stumbles into a world-altering quest.', 'In Stock'),
(4, 'To Kill a Mockingbird',               '1960-07-11', 10.99, 'Justice, race, and childhood in the American South.', 'In Stock'),
(5, 'The Great Gatsby',                    '1925-04-10',  8.99, 'Wealth, obsession, and the hollow American Dream.', 'Out of Stock'),
(6, 'The Hitchhiker\'s Guide to the Galaxy','1979-10-12', 11.99, 'The Earth is demolished. Don\'t panic.', 'In Stock');

-- Book Genres (linking books to genres by their IDs)
-- Dune (1)          -> Science Fiction (1)
-- 1984 (2)          -> Dystopian (2), Science Fiction (1)
-- Fellowship (3)    -> Fantasy (3)
-- Mockingbird (4)   -> Classic (4)
-- Gatsby (5)        -> Classic (4)
-- Hitchhiker's (6)  -> Science Fiction (1), Comedy (5)
INSERT INTO `book_genres` (`genre_id`, `book_id`) VALUES
(1, 1),
(1, 2),
(2, 2),
(3, 3),
(4, 4),
(4, 5),
(1, 6),
(5, 6);
```

the database:
```sql
```