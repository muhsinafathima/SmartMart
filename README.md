# 🛒 SmartMart — Supermarket Management System

A desktop-based supermarket management application developed using **Python, Tkinter and MySQL**. SmartMart provides separate interfaces for supermarket owners and customers, with features for managing products, inventory, shopping carts, orders and customer interactions.

## ✨ Features

### 👨‍💼 Owner Dashboard
- Owner registration and login.
- Add, update and delete products.
- Manage product prices and stock quantities.
- Monitor low-stock products.
- Track product expiry dates.
- Manage customer orders.
- Create and manage discount offers.
- Respond to customer messages.
- Publish store announcements.
- View customer reviews.

### 🛍️ Customer Dashboard
- Customer registration and login.
- Browse available products.
- Add products to a shopping cart.
- Update cart quantities.
- Place and view orders.
- Access available discounts.
- Send messages to the store owner.
- Submit product ratings and reviews.
- View store announcements.

## 🧰 Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Tkinter | Graphical user interface |
| MySQL | Database management |
| mysql-connector-python | Python–MySQL connectivity |

## 📁 Project Structure

```text
SmartMart/
│
├── SmartMart.py       # Main application
├── Database.sql       # MySQL database schema
├── requirements.txt   # Python dependencies
├── README.md          # Project documentation
└── .gitignore         # Git ignored files
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/muhsinafathima/SmartMart.git
cd SmartMart
```

### 2. Install dependencies

Make sure Python and MySQL are installed.

```bash
pip install -r requirements.txt
```

### 3. Set up the database

- Start your MySQL server.
- Open MySQL Workbench or your preferred MySQL client.
- Execute the `Database.sql` file to create the `shopdb` database and its tables.

### 4. Configure database credentials

The application reads the MySQL password from an environment variable.

On macOS or Linux:

```bash
export SMARTMART_DB_PASSWORD='your_mysql_password'
```

Replace the placeholder with your local MySQL password.

### 5. Run the application

```bash
python SmartMart.py
```

## 🔐 Security Note

This is an educational project. The current implementation uses basic password storage for application owner and customer accounts. It is not intended for production use without additional security improvements, including password hashing and stronger authentication.

Database credentials should be configured locally and should never be committed to the repository.

## 🎓 Project Background

SmartMart was developed as a **Class 12 Computer Science project** to explore Python GUI development, relational database management and the integration of Python with MySQL.

The project demonstrates how a desktop application can combine database operations with an interactive graphical interface to support everyday supermarket management tasks.

## 👩‍💻 Author

**Muhsina Fathima**

GitHub: [@muhsinafathima](https://github.com/muhsinafathima)

---

*Built with Python and MySQL.*