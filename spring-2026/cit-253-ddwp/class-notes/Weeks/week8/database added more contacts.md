```sql
INSERT INTO `contact` (`name_first`, `name_middle`, `name_last`, `title`, `organization`, `address_1`, `city`, `state`, `postal_code`, `phone_land`, `phone_cell`, `phone_fax`, `email`, `web_site`, `notes`) VALUES
-- Adding more 'Smiths' to test duplicate last names
('Alice', 'K', 'Smith', 'Accountant', 'Acme Corp', '124 Main St', 'Cynthiana', 'KY', '41031', '555-3131', '555-3232', '555-3333', 'alice@example.com', 'www.acme.com', 'Duplicate test'),
('Bob', 'L', 'Smith', 'Foreman', 'Build It', '777 Brick Rd', 'Indianapolis', 'IN', '46201', '555-3434', '555-3535', '555-3636', 'bob@example.com', 'www.build.com', 'Duplicate test'),

-- Adding more 'Millers'
('Charlie', 'M', 'Miller', 'Driver', 'Miller Ltd', '457 Oak Rd', 'Columbus', 'OH', '43085', '555-3737', '555-3838', '555-3939', 'charlie@example.com', 'www.miller.com', ''),
('Diane', 'N', 'Miller', 'Chef', 'Miller Eats', '101 Food Blvd', 'Richmond', 'VA', '23173', '555-4040', '555-4141', '555-4242', 'diane@example.com', 'www.millereats.com', ''),

-- Adding more 'Wilsons'
('Edward', 'O', 'Wilson', 'HR', 'Global Inc', '790 Pine Ln', 'Richmond', 'VA', '23173', '555-4343', '555-4444', '555-4545', 'ed@example.com', 'www.global.com', ''),
('Fiona', 'P', 'Wilson', 'IT Support', 'Tech Sol', '322 Elm St', 'Indianapolis', 'IN', '46201', '555-4646', '555-4747', '555-4848', 'fiona@example.com', 'www.tech.com', ''),

-- Adding more 'Taylors'
('George', 'Q', 'Taylor', 'Sales', 'Retail Hub', '754 Walnut Ave', 'Fort Wayne', 'IN', '46706', '555-4949', '555-5050', '555-5151', 'george@example.com', 'www.retail.com', ''),
('Hannah', 'R', 'Taylor', 'Marketing', 'Davis Group', '988 Cedar Ct', 'Cincinnati', 'OH', '45201', '555-5252', '555-5353', '555-5454', 'hannah@example.com', 'www.davis.com', ''),

-- Adding new unique names for variety
('Ian', 'S', 'Zimmerman', 'Architect', 'Design Co', '202 Stone Way', 'Lexington', 'KY', '40502', '555-5555', '555-5656', '555-5757', 'ian@example.com', 'www.design.com', 'Unique test'),
('Karen', 'T', 'Young', 'Developer', 'Code Shop', '303 Logic Ln', 'Louisville', 'KY', '40201', '555-5858', '555-5959', '555-6060', 'karen@example.com', 'www.codeshop.com', 'Unique test');
```