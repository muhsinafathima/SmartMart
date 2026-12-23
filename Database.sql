-- SmartMart schema
-- Not present in the original printed source (the PDF only contained the
-- Python application code). Built from every table/column name and
-- constraint the application's queries actually require.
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