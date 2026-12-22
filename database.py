import sqlite3

DATABASE_NAME = "library.db"


def connect_db():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        isbn TEXT UNIQUE,
        quantity INTEGER NOT NULL
    )""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        email TEXT UNIQUE,
        phone TEXT UNIQUE,
        address TEXT,
        father_name TEXT
    )""")
    # Add the column to existing databases without losing member records.
    cursor.execute("PRAGMA table_info(members)")
    member_columns = [row[1] for row in cursor.fetchall()]
    if "father_name" not in member_columns:
        cursor.execute("ALTER TABLE members ADD COLUMN father_name TEXT")

    cursor.execute("""CREATE TABLE IF NOT EXISTS borrow_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER NOT NULL,
        member_id INTEGER NOT NULL,
        borrow_date TEXT NOT NULL,
        due_date TEXT NOT NULL,
        return_date TEXT,
        status TEXT DEFAULT 'Borrowed',
        FOREIGN KEY (book_id) REFERENCES books(id),
        FOREIGN KEY (member_id) REFERENCES members(id)
    )""")
    conn.commit()
    conn.close()


# ---------- Books ----------

def add_book(title, author, isbn, quantity):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO books (title, author, isbn, quantity) VALUES (?, ?, ?, ?)",
        (title, author, isbn, quantity)
    )
    conn.commit()
    conn.close()


def get_books():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books")
    books = cursor.fetchall()
    conn.close()
    return books


def search_books(keyword):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM books WHERE title LIKE ? OR author LIKE ? OR isbn LIKE ?",
        (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%")
    )
    books = cursor.fetchall()
    conn.close()
    return books


def delete_book(book_id):
    """Delete a book only when it has no active loans.

    Returned borrowing records for this book are removed as part of the
    deletion because the database links those records to the book.
    """
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("BEGIN IMMEDIATE")
        cursor.execute(
            "SELECT COUNT(*) FROM borrow_records WHERE book_id = ? AND status = 'Borrowed'",
            (book_id,)
        )
        if cursor.fetchone()[0] > 0:
            raise ValueError("Cannot delete this book while it is currently borrowed.")
        cursor.execute("DELETE FROM borrow_records WHERE book_id = ?", (book_id,))
        cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))
        if cursor.rowcount == 0:
            raise ValueError("Book not found.")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def update_book(book_id, title, author, isbn, quantity):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE books SET title = ?, author = ?, isbn = ?, quantity = ? WHERE id = ?",
        (title, author, isbn, quantity, book_id)
    )
    conn.commit()
    conn.close()


# ---------- Members ----------

def add_member(full_name, email, phone, address, father_name=""):
    conn = connect_db()
    cursor = conn.cursor()
    # Convert empty strings to None so SQLite UNIQUE allows multiple blanks
    email = email.strip() if email and email.strip() else None
    phone = phone.strip() if phone and phone.strip() else None
    cursor.execute(
        "INSERT INTO members (full_name, email, phone, address, father_name) VALUES (?, ?, ?, ?, ?)",
        (full_name, email, phone, address, father_name)
    )
    conn.commit()
    conn.close()


def get_members():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM members")
    members = cursor.fetchall()
    conn.close()
    return members


def update_member(member_id, full_name, email, phone, address, father_name=""):
    conn = connect_db()
    cursor = conn.cursor()
    # Convert empty strings to None so SQLite UNIQUE allows multiple blanks
    email = email.strip() if email and email.strip() else None
    phone = phone.strip() if phone and phone.strip() else None
    cursor.execute(
        "UPDATE members SET full_name = ?, email = ?, phone = ?, address = ?, father_name = ? WHERE id = ?",
        (full_name, email, phone, address, father_name, member_id)
    )
    conn.commit()
    conn.close()


def delete_member(member_id):
    """Delete a member only when they have no active borrowed books.

    Returned borrowing records for this member are removed as part of the
    deletion because the database links those records to the member.
    """
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("BEGIN IMMEDIATE")
        cursor.execute(
            "SELECT COUNT(*) FROM borrow_records WHERE member_id = ? AND status = 'Borrowed'",
            (member_id,)
        )
        if cursor.fetchone()[0] > 0:
            raise ValueError("Cannot delete this member while they have a book that has not been returned.")
        cursor.execute("DELETE FROM borrow_records WHERE member_id = ?", (member_id,))
        cursor.execute("DELETE FROM members WHERE id = ?", (member_id,))
        if cursor.rowcount == 0:
            raise ValueError("Member not found.")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def search_members(keyword):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM members WHERE full_name LIKE ? OR email LIKE ? OR phone LIKE ? OR father_name LIKE ?",
        (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%", f"%{keyword}%")
    )
    members = cursor.fetchall()
    conn.close()
    return members


# ---------- Borrowing ----------

def borrow_book(book_id, member_id, borrow_date, due_date):
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("BEGIN IMMEDIATE")
        cursor.execute("SELECT quantity FROM books WHERE id = ?", (book_id,))
        book = cursor.fetchone()
        if book is None:
            raise ValueError("Book not found.")
        if book[0] <= 0:
            raise ValueError("No available copies of this book.")
        cursor.execute(
            """INSERT INTO borrow_records
               (book_id, member_id, borrow_date, due_date, status)
               VALUES (?, ?, ?, ?, 'Borrowed')""",
            (book_id, member_id, borrow_date, due_date)
        )
        cursor.execute(
            "UPDATE books SET quantity = quantity - 1 WHERE id = ?",
            (book_id,)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_borrow_records():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM borrow_records")
    records = cursor.fetchall()
    conn.close()
    return records


def return_book(record_id, return_date):
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("BEGIN IMMEDIATE")
        cursor.execute(
            "SELECT book_id, status FROM borrow_records WHERE id = ?",
            (record_id,)
        )
        record = cursor.fetchone()
        if record is None:
            raise ValueError("Borrowing record not found.")
        book_id, status = record
        if status == "Returned":
            raise ValueError("This book has already been returned.")
        cursor.execute(
            "UPDATE borrow_records SET return_date = ?, status = 'Returned' WHERE id = ?",
            (return_date, record_id)
        )
        cursor.execute(
            "UPDATE books SET quantity = quantity + 1 WHERE id = ?",
            (book_id,)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# ---------- Dashboard statistics ----------

def get_total_books():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM books")
    total = cursor.fetchone()[0]
    conn.close()
    return total


def get_total_members():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM members")
    total = cursor.fetchone()[0]
    conn.close()
    return total


def get_borrowed_books():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM borrow_records WHERE status = 'Borrowed'")
    total = cursor.fetchone()[0]
    conn.close()
    return total


def get_available_books():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COALESCE(SUM(quantity), 0) FROM books")
    total = cursor.fetchone()[0]
    conn.close()
    return total