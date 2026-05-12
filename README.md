# 💰 Expense Tracker Web Application

This is a full-stack **Expense Tracker Web Application** built using **Flask (Python)**.
It helps users to manage their daily expenses, categorize spending, visualize data, and export reports in CSV format.

It also includes **authentication, password reset with OTP, and secure user sessions**.

---

## 🎯 Features

### 👤 User Authentication

* User Registration
* Login / Logout
* Password Hashing (secure storage)
* Forgot Password with OTP verification (Email based)

---

### 💸 Expense Management

* Add new expenses
* Edit existing expenses
* Delete expenses
* Categorize expenses (Food, Travel, Shopping, etc.)
* Custom category support

---

### 📊 Dashboard Features

* View all expenses
* Filter by:

  * Category
  * Date range
* Total expense calculation
* Category-wise expense breakdown

---

### 📈 Data Visualization

* Category-wise expense chart (JSON data used for frontend graphs)

---

### 📁 Data Export

* Export expense report as **CSV file**

---

## 🛠️ Technologies Used

* Python 🐍
* Flask 🌐
* Flask-SQLAlchemy 🗄️
* Flask-Login 🔐
* Flask-Mail 📧
* SQLite / SQL Database
* HTML, CSS, JavaScript (Frontend)
* Jinja2 Templates

---

## 🔐 Security Features

* Password hashing using Werkzeug
* OTP-based password recovery
* User-specific data protection
* Login-required dashboard access
