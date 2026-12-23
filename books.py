import customtkinter as ctk
import tkinter.messagebox as messagebox
import sqlite3
from tkinter import ttk

from database import (add_book, get_books, search_books, delete_book,
                      update_book)
from admin_auth import require_admin


def show_books(main_content):
    for widget in main_content.winfo_children():
        widget.destroy()

    selected_id = {"value": None}

    heading = ctk.CTkLabel(main_content, text="Books Management",
                           font=("Arial", 28, "bold"))
    heading.pack(pady=(20, 20))

    # Book form
    form = ctk.CTkFrame(main_content)
    form.pack(fill="x", padx=20, pady=10)
    title_entry = ctk.CTkEntry(form, placeholder_text="Book Title", width=180)
    title_entry.grid(row=0, column=0, padx=10, pady=15)
    author_entry = ctk.CTkEntry(form, placeholder_text="Author", width=180)
    author_entry.grid(row=0, column=1, padx=10, pady=15)
    isbn_entry = ctk.CTkEntry(form, placeholder_text="ISBN", width=150)
    isbn_entry.grid(row=0, column=2, padx=10, pady=15)
    quantity_entry = ctk.CTkEntry(form, placeholder_text="Quantity", width=100)
    quantity_entry.grid(row=0, column=3, padx=10, pady=15)

    def save_book():
        title = title_entry.get().strip()
        author = author_entry.get().strip()
        isbn = isbn_entry.get().strip()
        quantity = quantity_entry.get().strip()
        if not title or not author or not isbn or not quantity:
            messagebox.showwarning("Missing Information",
                                   "Please fill in all fields.")
            return
        try:
            quantity = int(quantity)
            if quantity <= 0:
                raise ValueError
            if selected_id["value"] is None:
                add_book(title, author, isbn, quantity)
                messagebox.showinfo("Success", "Book added successfully!")
            else:
                update_book(selected_id["value"], title, author, isbn, quantity)
                messagebox.showinfo("Success", "Book updated successfully!")
            clear_form()
            load_books()
        except ValueError:
            messagebox.showerror("Invalid Quantity",
                                 "Quantity must be a positive whole number.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate ISBN",
                                 "This ISBN already exists.")
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    def clear_form():
        title_entry.delete(0, "end")
        author_entry.delete(0, "end")
        isbn_entry.delete(0, "end")
        quantity_entry.delete(0, "end")
        selected_id["value"] = None
        save_button.configure(text="Add Book")

    save_button = ctk.CTkButton(form, text="Add Book", command=save_book,
                                width=120)
    save_button.grid(row=0, column=4, padx=10, pady=15)
    clear_button = ctk.CTkButton(form, text="Clear", command=clear_form,
                                 width=80)
    clear_button.grid(row=0, column=5, padx=10, pady=15)

    # Search section
    search_frame = ctk.CTkFrame(main_content)
    search_frame.pack(fill="x", padx=20, pady=10)

    search_entry = ctk.CTkEntry(
        search_frame,
        placeholder_text="Search by title, author or ISBN...",
        width=300
    )
    search_entry.pack(side="left", padx=10, pady=10)

    # Treeview table
    table_frame = ctk.CTkFrame(main_content)
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    columns = ("ID", "Title", "Author", "ISBN", "Quantity")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                        height=12)
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=130, anchor="w")
    tree.pack(fill="both", expand=True, padx=5, pady=5)

    # Action buttons
    button_row = ctk.CTkFrame(main_content, fg_color="transparent")
    button_row.pack(fill="x", padx=20, pady=(0, 10))

    def edit_selected():
        if not require_admin("edit this book"):
            return
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("No Selection",
                                   "Please select a book row first.")
            return
        values = tree.item(selected[0], "values")
        selected_id["value"] = int(values[0])
        title_entry.delete(0, "end")
        title_entry.insert(0, values[1])
        author_entry.delete(0, "end")
        author_entry.insert(0, values[2])
        isbn_entry.delete(0, "end")
        isbn_entry.insert(0, values[3])
        quantity_entry.delete(0, "end")
        quantity_entry.insert(0, values[4])
        save_button.configure(text="Update Book")

    def delete_selected():
        if not require_admin("edit this book"):
            return
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("No Selection",
                                   "Please select a book row first.")
            return
        values = tree.item(selected[0], "values")
        book_id = int(values[0])
        confirm = messagebox.askyesno("Confirm Delete",
                                      f"Delete '{values[1]}'?")
        if not confirm:
            return
        try:
            delete_book(book_id)
            messagebox.showinfo("Success", "Book deleted successfully!")
            load_books()
        except ValueError as error:
            messagebox.showerror("Cannot Delete", str(error))
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    edit_button = ctk.CTkButton(button_row, text="Edit Selected",
                                command=edit_selected, width=120)
    edit_button.pack(side="left", padx=5)
    delete_button = ctk.CTkButton(button_row, text="Delete Selected",
                                  command=delete_selected, width=120,
                                  fg_color="#C0393B", hover_color="#922B21")
    delete_button.pack(side="left", padx=5)

    def load_books(keyword=""):
        for row in tree.get_children():
            tree.delete(row)
        if keyword:
            books = search_books(keyword)
        else:
            books = get_books()
        if not books:
            messagebox.showinfo("Search", "No books found.")
            return
        for book in books:
            tree.insert("", "end", values=book)

    search_button = ctk.CTkButton(
        search_frame, text="Search",
        command=lambda: load_books(search_entry.get().strip())
    )
    search_button.pack(side="left", padx=5)

    all_button = ctk.CTkButton(
        search_frame, text="Show All",
        command=lambda: [search_entry.delete(0, "end"), load_books()]
    )
    all_button.pack(side="left", padx=5)

    load_books()