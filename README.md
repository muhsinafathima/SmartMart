# SmartMart

A supermarket management system built using Python, Tkinter and MySQL.

SmartMart is a desktop application developed to manage basic supermarket operations. It provides separate interfaces for the store owner and customers.

## Features

### Owner
- Add, update and delete products
- Manage product prices and stock
- Monitor low-stock items and expiry dates
- View and manage customer orders
- Create discount offers
- Reply to customer messages
- Post store announcements
- View product reviews

### Customer
- Register and log in
- Browse available products
- Add products to the shopping cart
- Place and view orders
- Apply discount codes
- Contact the store owner
- Submit product reviews
- View store announcements

## Technologies

- Python
- Tkinter
- MySQL
- mysql-connector-python

## Project Structure

```text
SmartMart/
├── SmartMart.py
├── Database.sql
├── requirements.txt
├── README.md
└── .gitignore
```

## Setup

### Prerequisites

- Python 3
- MySQL Server

### 1. Clone the repository

```bash
git clone https://github.com/muhsinafathima/SmartMart.git
cd SmartMart
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up the database

Run `Database.sql` in MySQL to create the `shopdb` database and required tables.

### 4. Configure the database password

Set the `SMARTMART_DB_PASSWORD` environment variable.

**macOS / Linux:**

```bash
export SMARTMART_DB_PASSWORD='your_mysql_password'
```

### 5. Run the application

```bash
python SmartMart.py
```

## Notes

This project was developed as a Class 12 Computer Science project. It is intended for educational purposes and has not been designed for production deployment.

## Author

Muhsina Fathima

[GitHub Profile](https://github.com/muhsinafathima)