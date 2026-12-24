# library-app
## LIBRARY MANAGMENT SYSTEM
## Group members and their ID
| NO | Name  | ID NO |
|---|---|---|
| 1 | Endale Kibemo | NSR\0588\18 |
| 2 | Helina Gebreyohanes | NSR\0857\18 |
| 3 | Leul Aklilu  | NSR\1013\18 |
| 4 | Leul Tadesse | NSR\1014\18 |
| 5 | Sisay Endale | NSR\1526\18 |

## About The App
# 📚 Library Management System

A desktop-based Library Management System built with **Python**, **CustomTkinter**, and **SQLite**. It provides an intuitive interface to manage books, members, borrowing, returns, and administrator security.

---

## ✨ Features

- **Dashboard**: View real-time statistics (Total Books, Total Members, Borrowed Books, Available Books).
- **Books Management**: Add, update, delete, and search books by title, author, or ISBN.
- **Members Management**: Register, edit, delete, and search members with strict validation (Gmail email, phone format, capitalization).
- **Borrow Books**: Issue books to members with borrow and due date validation.
- **Return Books**: Process book returns and update inventory automatically.
- **Admin Protection**: Password-protected edit/delete actions using salted PBKDF2-SHA256 hashing.
- **Settings**: Toggle between Dark, Light, and System appearance modes.

---

## 🛠️ Tech Stack

- **Language**: Python 3
- **GUI Framework**: CustomTkinter & Tkinter (`ttk.Treeview`)
- **Database**: SQLite 3
- **Security**: `hashlib.pbkdf2_hmac` (310,000 iterations), `hmac.compare_digest`

---

## 📂 Project Structure

```text
library_management_system/
│
├── main.py              # Application entry point
├── settings.py          # Window & theme configuration
├── navigation.py        # Sidebar navigation & page routing
├── database.py          # SQLite schema and CRUD operations
├── admin_auth.py        # Admin password hashing & verification
│
├── dashboard.py         # Dashboard statistics page
├── books.py             # Books management page
├── members.py           # Members management page
├── borrow_books.py      # Borrowing page
├── return_books.py      # Returning page
├── admin_page.py        # Admin password setup/change page
└── settings_page.py     # Appearance settings page
```

---

## 🚀 Installation & Setup

### 1. Prerequisites
Ensure you have Python 3.8+ installed.

### 2. Install Dependencies
```bash
pip install customtkinter
```

### 3. Run the Application
```bash
python main.py
```

The SQLite database (`library.db`) and required tables are created automatically on first launch.

---

## 🔐 Admin Authentication

- Editing and deleting books, members, and returning books require administrator verification.
- On first use, go to the **Admin** page to create an 8+ character password.
- Passwords are stored as salted PBKDF2 hashes — never in plain text.

---

## ✅ Validation Rules

- **Member Names**: Letters only, each word capitalized.
- **Email**: Must end with `@gmail.com`.
- **Phone**: 10 digits starting with `09` or `07` (Note: Borrowing currently enforces `09` strictly).
- **Dates**: Borrow date must be today; due date must be after today (`YYYY-MM-DD`).
- **Deletion Safety**: Books/members with active borrowed records cannot be deleted.

---

## 📌 Notes

- Empty email/phone fields are stored as `NULL` to allow multiple blank entries under SQLite `UNIQUE` constraints.
- Foreign keys are enabled (`PRAGMA foreign_keys = ON`) to maintain data integrity.

---

## 👥 Author

Developed as a Library Management System project.