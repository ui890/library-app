"""Password-protected administrator authentication."""
import hashlib
import hmac
import os
import sqlite3
import tkinter.messagebox as messagebox
from tkinter import simpledialog

from database import connect_db

_ITERATIONS = 310_000


def _ensure_admin_table():
    conn = connect_db()
    try:
        conn.execute("""CREATE TABLE IF NOT EXISTS admin_auth (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            salt BLOB NOT NULL,
            password_hash BLOB NOT NULL,
            iterations INTEGER NOT NULL
        )""")
        conn.commit()
    finally:
        conn.close()


def has_admin_password():
    _ensure_admin_table()
    conn = connect_db()
    try:
        return conn.execute("SELECT 1 FROM admin_auth WHERE id = 1").fetchone() is not None
    finally:
        conn.close()


def set_admin_password(password):
    if len(password) < 8:
        raise ValueError("Admin password must contain at least 8 characters.")
    _ensure_admin_table()
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _ITERATIONS)
    conn = connect_db()
    try:
        conn.execute(
            "INSERT INTO admin_auth (id, salt, password_hash, iterations) VALUES (1, ?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET salt=excluded.salt, "
            "password_hash=excluded.password_hash, iterations=excluded.iterations",
            (salt, digest, _ITERATIONS),
        )
        conn.commit()
    finally:
        conn.close()


def verify_admin_password(password):
    _ensure_admin_table()
    conn = connect_db()
    try:
        row = conn.execute(
            "SELECT salt, password_hash, iterations FROM admin_auth WHERE id = 1"
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        return False
    salt, expected, iterations = row
    actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return hmac.compare_digest(actual, expected)


def require_admin(action="perform this action"):
    if not has_admin_password():
        messagebox.showwarning(
            "Admin Setup Required",
            "Set an administrator password on the Admin page before you " + action + ".",
        )
        return False
    password = simpledialog.askstring(
        "Administrator Verification",
        "Enter the administrator password to " + action + ":",
        show="*",
    )
    if password is None:
        return False
    if not verify_admin_password(password):
        messagebox.showerror("Access Denied", "Incorrect administrator password.")
        return False
    return True
