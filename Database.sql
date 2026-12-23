-- SmartMart: complete database setup and combined sample data
-- Run this once against MySQL before starting smartmart.py.

CREATE DATABASE IF NOT EXISTS shopdb;
USE shopdb;

-- ---------- Owners ----------
CREATE TABLE IF NOT EXISTS owners (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL
);

-- ---------- Customers ----------
-- customer_login() reads r[0] as the customer's id, so id must be first/PK.
CREATE TABLE IF NOT EXISTS customers (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL
);

-- ---------- Products ----------
-- Referenced columns: id, name, price, qty, min_qty, expiry_date
CREATE TABLE IF NOT EXISTS products (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(150) NOT NULL,
    price       DECIMAL(10,2) NOT NULL,
    qty         INT NOT NULL DEFAULT 0,
    min_qty     INT NOT NULL DEFAULT 0,
    expiry_date DATE NULL
);

-- ---------- Carts ----------
-- gui_add_to_cart does SELECT quantity ... WHERE customer=%s AND product_id=%s
-- then either UPDATE or INSERT (manual upsert), so no DB-level unique
-- constraint is required for that path to work, but one is added anyway
-- to protect data integrity if rows are ever written another way.
CREATE TABLE IF NOT EXISTS carts (
    customer   VARCHAR(100) NOT NULL,
    product_id INT NOT NULL,
    quantity   INT NOT NULL,
    PRIMARY KEY (customer, product_id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- ---------- Orders ----------
-- status is used with values: 'placed' (default), 'shipped', 'cancelled'
CREATE TABLE IF NOT EXISTS orders (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    customer   VARCHAR(100) NOT NULL,
    total      DECIMAL(10,2) NOT NULL,
    order_date DATETIME NOT NULL,
    status     VARCHAR(20) NOT NULL DEFAULT 'placed'
);

-- ---------- Order items ----------
CREATE TABLE IF NOT EXISTS order_items (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    order_id   INT NOT NULL,
    product_id INT NOT NULL,
    qty        INT NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- ---------- Messages ----------
CREATE TABLE IF NOT EXISTS messages (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    customer VARCHAR(100) NOT NULL,
    message  TEXT NOT NULL,
    reply    TEXT NULL
);

-- ---------- Discounts ----------
-- code is looked up directly (SELECT discount FROM discounts WHERE code=%s),
-- so it must be unique.
CREATE TABLE IF NOT EXISTS discounts (
    code     VARCHAR(50) NOT NULL PRIMARY KEY,
    discount DECIMAL(5,2) NOT NULL
);

-- ---------- Pending discounts ----------
-- REPLACE INTO pending_discounts (customer, discount_percent) requires
-- customer to be a unique/primary key for REPLACE to behave as an upsert.
CREATE TABLE IF NOT EXISTS pending_discounts (
    customer         VARCHAR(100) NOT NULL PRIMARY KEY,
    discount_percent DECIMAL(5,2) NOT NULL
);

-- ---------- Reviews ----------
CREATE TABLE IF NOT EXISTS reviews (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    product_id  INT NOT NULL,
    customer    VARCHAR(100) NOT NULL,
    rating      INT NOT NULL,
    review      TEXT NULL,
    review_date DATETIME NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- ---------- Announcements ----------
-- active defaults to TRUE so gui_view_announcements() finds new posts;
-- delete_expired_announcements() removes rows past expires_at.
CREATE TABLE IF NOT EXISTS announcements (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    title      VARCHAR(200) NOT NULL,
    body       TEXT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at DATETIME NULL,
    active     BOOLEAN NOT NULL DEFAULT TRUE
);

USE shopdb;

-- ---------- All owners ----------
INSERT INTO owners (id, username, password) VALUES
(1, 'admin', 'admin123'),
(2, 'store_mgr', 'mgr123'),
(3, 'shop_admin2', 'admin2pass');

-- ---------- All customers ----------
INSERT INTO customers (id, username, password) VALUES
(101, 'priya', 'priya123'),
(102, 'rahul', 'rahul123'),
(103, 'meera', 'meera123'),
(104, 'arjun', 'arjun123'),
(105, 'divya', 'divya123'),
(106, 'karthik', 'karthik123'),
(107, 'sanjay',  'sanjay123'),
(108, 'lakshmi', 'lakshmi123'),
(109, 'vignesh', 'vignesh123'),
(110, 'anjali',  'anjali123'),
(111, 'rohan',   'rohan123'),
(112, 'nithya',  'nithya123');

-- ---------- All products ----------
INSERT INTO products (id, name, price, qty, min_qty, expiry_date) VALUES
(1,  'Rice (5kg)',               450.00, 40, 10, '2027-06-15'),
(2,  'Wheat Flour (5kg)',        220.00, 35, 10, '2027-04-10'),
(3,  'Sunflower Oil (1L)',       180.00, 5,  10, '2027-01-20'),  
(4,  'Toor Dal (1kg)',           140.00, 0,  5,  '2027-03-01'),  
(5,  'Basmati Rice Premium',     550.00, 20, 5,  NULL),
(6,  'Milk (1L)',                60.00,  50, 15, '2026-12-26'),  
(7,  'Brown Bread',              45.00,  2,  5,  '2026-12-20'),  
(8,  'chocolate',                20.00,  100,20, '2027-08-01'),  
(9,  'Surprise Gift',            0.00,   30, 5,  NULL),          
(10, 'Tea Powder (250g)',        95.00,  25, 10, '2027-02-14'),
(11, 'Biscuits Pack',            30.00,  60, 15, '2026-12-30'),
(12, 'Hand Sanitizer (200ml)',   85.00,  45, 10, '2028-01-01'),
(14, 'Moong Dal (1kg)',              160.00, 30, 10, '2027-05-01'),
(15, 'Chana Dal (1kg)',              130.00, 25, 10, '2027-05-01'),
(16, 'Urad Dal (1kg)',               150.00, 20, 10, '2027-04-01'),
(17, 'Poha (500g)',                  50.00,  40, 15, '2027-03-01'),
(18, 'Semolina / Sooji (1kg)',       60.00,  35, 10, '2027-06-01'),
(19, 'Besan (1kg)',                  90.00,  28, 10, '2027-05-15'),
(20, 'Maida (1kg)',                  55.00,  32, 10, '2027-04-20'),
(21, 'Groundnut Oil (1L)',           210.00, 18, 8,  '2027-02-10'),
(22, 'Mustard Oil (1L)',             190.00, 0,  8,  '2027-02-15'),
(23, 'Coconut Oil (500ml)',          150.00, 22, 8,  '2027-07-01'),
(24, 'Curd (500g)',                  35.00,  20, 10, '2026-12-25'),
(25, 'Paneer (200g)',                80.00,  4,  10, '2026-12-24'),
(26, 'Butter (100g)',                55.00,  15, 10, '2027-03-10'),
(27, 'Cheese Slices (10pcs)',        120.00, 12, 8,  '2027-02-20'),
(28, 'White Bread',                  40.00,  0,  5,  '2026-12-19'),
(29, 'Burger Buns (pack of 6)',      55.00,  18, 8,  '2026-12-28'),
(30, 'Rusk (200g)',                  45.00,  30, 10, '2027-05-01'),
(31, 'Coffee Powder (200g)',         180.00, 25, 10, '2027-09-01'),
(32, 'Green Tea (25 bags)',          150.00, 20, 8,  '2027-10-01'),
(33, 'Cola (750ml)',                 45.00,  60, 20, '2027-06-01'),
(34, 'Mango Juice (1L)',             95.00,  30, 10, '2027-04-01'),
(35, 'Mineral Water (1L)',           20.00,  100,30, '2028-01-01'),
(36, 'Potato Chips',                 30.00,  50, 15, '2027-03-15'),
(37, 'Namkeen Mixture (200g)',       60.00,  25, 10, '2027-03-01'),
(38, 'Cream Biscuits',               25.00,  45, 15, '2027-02-01'),
(39, 'Instant Noodles (pack of 4)',  56.00,  40, 15, '2027-08-01'),
(40, 'Popcorn (100g)',               35.00,  20, 10, '2027-01-01'),
(41, 'Turmeric Powder (200g)',       45.00,  30, 10, NULL),
(42, 'Chilli Powder (200g)',         55.00,  28, 10, NULL),
(43, 'Garam Masala (100g)',          70.00,  20, 8,  NULL),
(44, 'Salt (1kg)',                   25.00,  50, 15, NULL),
(45, 'Sugar (1kg)',                  48.00,  45, 15, NULL),
(46, 'Toothpaste (150g)',            65.00,  35, 10, NULL),
(47, 'Bathing Soap (pack of 3)',     90.00,  30, 10, NULL),
(48, 'Shampoo (340ml)',              210.00, 18, 8,  NULL),
(49, 'Hand Wash (250ml)',            85.00,  22, 8,  NULL),
(50, 'Detergent Powder (1kg)',       110.00, 25, 10, NULL),
(51, 'Dishwash Liquid (500ml)',      95.00,  20, 8,  NULL);

-- ---------- All discounts ----------
INSERT INTO discounts (code, discount) VALUES
('WELCOME10',   10.00),
('FESTIVE20',   20.00),
('SUMMER15',    15.00),
('CLEARANCE5',  5.00),
('NEWUSER15', 15.00),
('DIWALI25',  25.00),
('FLAT50',    50.00);

-- ---------- All pending_discounts ----------
INSERT INTO pending_discounts (customer, discount_percent) VALUES
('divya',   10.00),
('karthik', 10.00),
('vignesh', 10.00);

-- ---------- All orders ----------
INSERT INTO orders (id, customer, total, order_date, status) VALUES
(1001, 'priya',   900.00, '2026-07-10 11:15:00', 'shipped'),
(1002, 'rahul',   400.00, '2026-07-22 14:05:00', 'shipped'),
(1003, 'meera',   550.00, '2026-08-03 09:40:00', 'cancelled'),
(1004, 'arjun',   310.00, '2026-08-15 18:30:00', 'shipped'),
(1005, 'divya',   90.00,  '2026-09-02 12:00:00', 'shipped'),   
(1006, 'karthik', 360.00, '2026-09-18 16:45:00', 'cancelled'),
(1007, 'priya',   535.00, '2026-10-05 10:20:00', 'shipped'),
(1008, 'rahul',   388.00, '2026-10-29 19:10:00', 'shipped'),   
(1009, 'divya',   550.00, '2026-11-05 15:00:00', 'shipped'),   
(1010, 'meera',   210.00, '2026-11-14 13:25:00', 'placed'),
(1011, 'divya',   450.00, '2026-12-01 08:50:00', 'placed'),
(1012, 'karthik', 645.00, '2026-12-15 17:00:00', 'placed'),    
(1013, 'priya',   200.00, '2026-12-23 07:30:00', 'placed'),
(2001, 'sanjay',  530.00, '2026-07-05 10:00:00', 'shipped'),
(2002, 'lakshmi', 212.50, '2026-07-18 15:30:00', 'shipped'),   
(2003, 'vignesh', 210.00, '2026-08-01 09:00:00', 'cancelled'),
(2004, 'anjali',  146.00, '2026-08-20 13:10:00', 'shipped'),
(2005, 'rohan',   330.00, '2026-09-05 17:40:00', 'shipped'),
(2006, 'nithya',  420.00, '2026-09-21 11:25:00', 'cancelled'),
(2007, 'sanjay',  280.00, '2026-10-02 08:15:00', 'shipped'),
(2008, 'lakshmi', 155.00, '2026-10-18 19:50:00', 'shipped'),
(2009, 'vignesh', 160.00, '2026-11-01 12:00:00', 'shipped'),
(2010, 'anjali',  160.00, '2026-11-12 16:35:00', 'shipped'),
(2011, 'rohan',   190.00, '2026-11-25 10:50:00', 'placed'),
(2012, 'nithya',  340.00, '2026-12-05 14:20:00', 'placed'),
(2013, 'sanjay',  235.00, '2026-12-10 09:30:00', 'placed'),
(2014, 'lakshmi', 210.00, '2026-12-18 18:05:00', 'placed'),
(2015, 'vignesh', 510.00, '2026-12-22 20:00:00', 'placed');

-- ---------- All order_items ----------
INSERT INTO order_items (order_id, product_id, qty) VALUES
(1001, 1, 2),
(1002, 2, 1), (1002, 6, 3),
(1003, 5, 1),
(1004, 10, 2), (1004, 11, 4),
(1005, 8, 5),
(1006, 3, 2),
(1007, 1, 1), (1007, 12, 1),
(1008, 2, 2), (1008, 7, 1),
(1009, 5, 1),
(1010, 6, 2), (1010, 11, 3),
(1011, 1, 1),
(1012, 5, 1), (1012, 10, 1),
(1013, 8, 10),
(2001, 14, 3), (2001, 44, 2),
(2002, 34, 2), (2002, 37, 1),
(2003, 48, 1),
(2004, 45, 2), (2004, 44, 2),
(2005, 31, 1), (2005, 32, 1),
(2006, 21, 2),
(2007, 39, 5),
(2008, 46, 1), (2008, 47, 1),
(2009, 24, 3), (2009, 26, 1),
(2010, 17, 2), (2010, 18, 1),
(2011, 30, 2), (2011, 35, 5),
(2012, 22, 1), (2012, 23, 1),
(2013, 19, 2), (2013, 20, 1),
(2014, 41, 1), (2014, 42, 1), (2014, 50, 1),
(2015, 27, 2), (2015, 29, 2), (2015, 25, 2);

-- ---------- All carts ----------
INSERT INTO carts (customer, product_id, quantity) VALUES
('rahul',   3,  2),
('karthik', 2,  1),
('karthik', 11, 2),
('meera',   1,  1),
('sanjay',  25, 2),   
('lakshmi', 34, 3),   
('vignesh', 40, 1),   
('anjali',  37, 2),   
('rohan',   46, 1),   
('priya',   21, 1),   
('divya',   32, 1);

-- ---------- All messages ----------
INSERT INTO messages (customer, message, reply) VALUES
('priya',   'Do you have organic rice available?', 'Not currently, but we are planning to stock it next month.'),
('rahul',   'The bread I received was already going stale, can I get a refund?', 'We are sorry about that! Please use the Cancel Order option if within the eligible window, or contact us for a refund.'),
('meera',   'When will milk delivery stock be refreshed?', NULL),
('arjun',   'Can you add more spice powders to the catalog?', 'Thanks for the suggestion, we will consider adding them soon!'),
('divya',   'Love the surprise gifts, any way to get them more often?', NULL),
('karthik', 'Search by price range does not show Basmati Rice, is it priced differently?', 'Basmati Rice Premium is Rs.550, slightly above the range you tried. Thanks for flagging!'),
('sanjay',  'Do you deliver to Kakkanad area?', 'Yes, we deliver across Kakkanad and nearby areas.'),
('lakshmi', 'Can I get a GST invoice for my orders?', NULL),
('vignesh', 'The shampoo bottle seal was broken on arrival.', 'Sorry to hear that, please reach out with your order ID for a replacement.'),
('anjali',  'Do you have gluten-free flour options?', NULL),
('rohan',   'Is Mineral Water available in 2L bottles too?', 'Not yet, but we are looking into adding that option.'),
('nithya',  'Can discount codes be combined with the lucky prize?', 'Currently only one discount can be applied per order, sorry for the inconvenience.');

-- ---------- All reviews ----------
INSERT INTO reviews (product_id, customer, rating, review, review_date) VALUES
(1,  'priya',   5, 'Great quality rice, will buy again!',        '2026-07-15 10:00:00'),
(12, 'priya',   4, 'Works well, good value.',                    '2026-10-10 12:30:00'),
(2,  'rahul',   4, 'Good flour for rotis.',                      '2026-07-28 09:15:00'),
(7,  'rahul',   2, 'Was a bit stale when delivered.',             '2026-11-02 18:45:00'),
(10, 'arjun',   5, 'Excellent tea powder, strong flavour.',       '2026-08-20 08:00:00'),
(11, 'arjun',   3, 'Average taste, nothing special.',             '2026-08-22 08:10:00'),
(8,  'divya',   5, 'Kids loved it!',                              '2026-09-06 17:20:00'),
(5,  'divya',   5, 'Premium quality, very aromatic.',             '2026-11-10 14:00:00'),
(6,  'meera',   4, 'Fresh milk, delivered on time.',              '2026-11-18 11:00:00'),
(14, 'sanjay',  4, 'Good quality moong dal.',                '2026-07-10 09:00:00'),
(34, 'lakshmi', 5, 'Fresh mango juice, kids love it.',        '2026-07-22 14:00:00'),
(45, 'anjali',  3, 'Decent sugar, nothing special.',          '2026-08-25 10:00:00'),
(31, 'rohan',   5, 'Great coffee aroma!',                     '2026-09-10 08:30:00'),
(39, 'sanjay',  4, 'Noodles taste good, quick to make.',      '2026-10-06 12:00:00'),
(47, 'lakshmi', 4, 'Soap smells nice, lasts long.',           '2026-10-22 19:00:00'),
(24, 'vignesh', 2, 'Curd was a bit sour this time.',          '2026-11-05 13:00:00'),
(17, 'anjali',  4, 'Poha cooks up nicely, good quality.',     '2026-11-16 17:00:00');

-- ---------- All announcements ----------
INSERT INTO announcements (title, body, created_at, expires_at, active) VALUES
('Festive Season Sale!',   'Get 20% off on select groceries this festive season using code FESTIVE20.', '2026-11-01 09:00:00', '2026-12-31 23:59:59', TRUE),
('New Stock Arrived',      'Fresh batch of Basmati Rice Premium and Tea Powder now in stock.',          '2026-12-10 10:00:00', '2027-01-10 10:00:00', TRUE),
('Holiday Hours Notice',   'We will have limited deliveries between Dec 24-26. Order early!',           '2026-12-20 08:00:00', '2026-12-26 23:59:59', TRUE),
('Diwali Offer - Ended',   'Diwali discount event has concluded. Thank you for shopping with us!',      '2026-10-15 09:00:00', '2026-10-25 23:59:59', TRUE),
('Republic Day Sale', 'Flat 50% off on select household items using code FLAT50, limited stock!', '2026-01-20 09:00:00', '2026-01-28 23:59:59', TRUE),
('New Branch Opening', 'We are opening a new branch in Kakkanad next month, stay tuned for exclusive offers!', '2026-12-18 10:00:00', '2027-01-18 10:00:00', TRUE);
