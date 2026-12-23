import customtkinter as ctk
import tkinter.messagebox as messagebox
import sqlite3
import re
from tkinter import ttk

from database import (add_book, get_books, search_books, delete_book,
                      update_book)


def show_books(main_content):
    # Clear existing content before rebuilding the page
    for widget in main_content.winfo_children():
        widget.destroy()

    # selected_id holds the DB id of the book being edited (None = add mode)
    # fields maps form key -> entry widget
    selected_id = {"value": None}
    fields = {}

    def get_selected():
        """Return the displayed values of the selected row, or None."""
        sel = tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select a book row first.")
            return None
        return tree.item(sel[0], "values")

    def save_book():
        """Validate form and either add a new book or update the selected one."""
        title, author, isbn, qty = (fields[k].get().strip() for k in
                                    ("title", "author", "isbn", "quantity"))
        # All fields are required
        if not all((title, author, isbn, qty)):
            messagebox.showwarning("Missing Information", "Please fill in all fields.")
            return
        # Author must contain at least one letter (rejects numbers-only / numbers+symbols)
        if not re.search(r"[A-Za-z]", author):
            messagebox.showerror("Invalid Author",
                                 "Author must contain at least one letter.")
            return
        try:
            qty = int(qty)
            if qty <= 0:
                raise ValueError
            # Add when no book is selected, otherwise update it
            if selected_id["value"] is None:
                add_book(title, author, isbn, qty)
                messagebox.showinfo("Success", "Book added successfully!")
            else:
                update_book(selected_id["value"], title, author, isbn, qty)
                messagebox.showinfo("Success", "Book updated successfully!")
            clear_form()
            load_books()
        except ValueError:
            messagebox.showerror("Invalid Quantity", "Quantity must be a positive whole number.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate ISBN", "This ISBN already exists.")
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    def clear_form():
        """Reset all form entries and exit edit mode."""
        for entry in fields.values():
            entry.delete(0, "end")
        selected_id["value"] = None
        save_button.configure(text="Add Book")

    def edit_selected():
        """Load the selected row into the form and switch to update mode."""
        values = get_selected()
        if not values:
            return
        selected_id["value"] = int(values[0])
        for key, val in zip(("title", "author", "isbn", "quantity"), values[1:]):
            fields[key].delete(0, "end")
            fields[key].insert(0, val)
        save_button.configure(text="Update Book")

    def delete_selected():
        """Delete the selected book after confirmation."""
        values = get_selected()
        if not values:
            return
        if not messagebox.askyesno("Confirm Delete", f"Delete '{values[1]}'?"):
            return
        try:
            delete_book(int(values[0]))
            messagebox.showinfo("Success", "Book deleted successfully!")
            load_books()
        except ValueError as error:
            messagebox.showerror("Cannot Delete", str(error))
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    def load_books(keyword=""):
        """Populate the table from the database (optionally filtered by keyword)."""
        for row in tree.get_children():
            tree.delete(row)
        books = search_books(keyword) if keyword else get_books()
        if not books:
            messagebox.showinfo("Search", "No books found.")
            return
        for book in books:
            tree.insert("", "end", values=book)

    def search():
        """Search books using the current search box text."""
        load_books(search_entry.get().strip())

    def show_all():
        """Clear the search box and reload all books."""
        search_entry.delete(0, "end")
        load_books()

    # --- Build UI ---
    ctk.CTkLabel(main_content, text="Books Management",
                 font=("Arial", 28, "bold")).pack(pady=(20, 20))

    # Form row: title, author, isbn, quantity
    form = ctk.CTkFrame(main_content)
    form.pack(fill="x", padx=20, pady=10)
    for i, (key, placeholder, width) in enumerate([
        ("title", "Book Title", 180), ("author", "Author", 180),
        ("isbn", "ISBN", 150), ("quantity", "Quantity", 100)
    ]):
        fields[key] = ctk.CTkEntry(form, placeholder_text=placeholder, width=width)
        fields[key].grid(row=0, column=i, padx=10, pady=15)

    save_button = ctk.CTkButton(form, text="Add Book", command=save_book, width=120)
    save_button.grid(row=0, column=4, padx=10, pady=15)
    ctk.CTkButton(form, text="Clear", command=clear_form, width=80).grid(
        row=0, column=5, padx=10, pady=15)

    # Search row
    search_frame = ctk.CTkFrame(main_content)
    search_frame.pack(fill="x", padx=20, pady=10)
    search_entry = ctk.CTkEntry(search_frame,
                                placeholder_text="Search by title, author or ISBN...",
                                width=300)
    search_entry.pack(side="left", padx=10, pady=10)
    ctk.CTkButton(search_frame, text="Search", command=search).pack(side="left", padx=5)
    ctk.CTkButton(search_frame, text="Show All", command=show_all).pack(side="left", padx=5)

    # Table
    table_frame = ctk.CTkFrame(main_content)
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)
    columns = ("Roll No", "Title", "Author", "ISBN", "Quantity")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=130, anchor="w")
    tree.pack(fill="both", expand=True, padx=5, pady=5)

    # Action buttons
    button_row = ctk.CTkFrame(main_content, fg_color="transparent")
    button_row.pack(fill="x", padx=20, pady=(0, 10))
    ctk.CTkButton(button_row, text="Edit Selected", command=edit_selected,
                  width=120).pack(side="left", padx=5)
    ctk.CTkButton(button_row, text="Delete Selected", command=delete_selected,
                  width=120, fg_color="#C0393B",
                  hover_color="#922B21").pack(side="left", padx=5)

    # Initial load
    load_books()
