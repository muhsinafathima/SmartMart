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
├── SmartMart_original.py
├── Database.sql
├── requirements.txt
├── README.md
└── .gitignore
```
## Project Preview

### Owner Dashboard

![Owner Dashboard Preview](SmarMart%20Preview/owner%20dashboard%20preview.gif)

### Customer Dashboard

![Customer Dashboard Preview](SmarMart%20Preview/customer%20dashboard%20preview.gif)

## Setup

### Prerequisites

- Python 3.13 (tested version)
- MySQL Server

### 1. Clone the repository

```bash
git clone https://github.com/muhsinafathima/SmartMart.git
cd SmartMart
```

### 2. Create and activate a virtual environment

**macOS / Linux:**

```bash
python3.13 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Set up the database

Run `Database.sql` in MySQL to create the `shopdb` database and required tables.

### 5. Configure the database password

Set the `SMARTMART_DB_PASSWORD` environment variable.

**macOS / Linux:**

```bash
export SMARTMART_DB_PASSWORD='your_mysql_password'
```

### 6. Run the application

```bash
python SmartMart.py
```

## Compatibility

The application uses custom Tkinter input dialogs to improve compatibility with macOS. The original version is retained separately as `SmartMart_original.py`.

## Notes

This project was developed as a Class 12 Computer Science project. It is intended for educational purposes and has not been designed for production deployment.

## Author

Muhsina Fathima

[GitHub Profile](https://github.com/muhsinafathima)
