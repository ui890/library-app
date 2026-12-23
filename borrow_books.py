import customtkinter as ctk
from tkinter import messagebox
from tkinter import ttk
import sqlite3
import re
from datetime import date, datetime

from database import (borrow_book, get_borrow_records,
                      get_books, get_members, return_book)
from admin_auth import require_admin


def show_borrow_books(main_content):
    for widget in main_content.winfo_children():
        widget.destroy()

    title_label = ctk.CTkLabel(main_content,
                               text="Borrow Books Management",
                               font=("Arial", 24, "bold"))
    title_label.pack(pady=15)

    form_frame = ctk.CTkFrame(main_content)
    form_frame.pack(fill="x", padx=20, pady=10)

    ctk.CTkLabel(form_frame, text="Select Book:").grid(row=0, column=0,
                                                       padx=10, pady=15)
    books = get_books()
    book_options = [f"{book[0]} - {book[1]}" for book in books if book[4] > 0]
    book_menu = ctk.CTkOptionMenu(
        form_frame,
        values=book_options if book_options else ["No available books"],
        width=220
    )
    book_menu.grid(row=0, column=1, padx=10, pady=15)

    ctk.CTkLabel(form_frame, text="Select Member:").grid(row=0, column=2,
                                                         padx=10, pady=15)
    members = get_members()
    member_options = [f"{member[0]} - {member[1]}" for member in members]
    member_menu = ctk.CTkOptionMenu(
        form_frame,
        values=member_options if member_options else ["No registered members"],
        width=220
    )
    member_menu.grid(row=0, column=3, padx=10, pady=15)

    ctk.CTkLabel(form_frame, text="Borrow Date:").grid(row=1, column=0,
                                                       padx=10, pady=15)
    borrow_date_entry = ctk.CTkEntry(form_frame,
                                     placeholder_text="YYYY-MM-DD",
                                     width=220)
    borrow_date_entry.grid(row=1, column=1, padx=10, pady=15)

    ctk.CTkLabel(form_frame, text="Due Date:").grid(row=1, column=2,
                                                    padx=10, pady=15)
    due_date_entry = ctk.CTkEntry(form_frame,
                                  placeholder_text="YYYY-MM-DD",
                                  width=220)
    due_date_entry.grid(row=1, column=3, padx=10, pady=15)

    # Treeview table
    table_frame = ctk.CTkFrame(main_content)
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    columns = ("ID", "Book ID", "Member ID", "Borrow Date", "Due Date",
               "Return Date", "Status")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                        height=10)
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=110, anchor="w")
    tree.pack(fill="both", expand=True, padx=5, pady=5)

    button_row = ctk.CTkFrame(main_content, fg_color="transparent")
    button_row.pack(fill="x", padx=20, pady=(0, 10))

    def refresh_selection_menus():
        current_books = get_books()
        current_members = get_members()
        available_books = [f"{book[0]} - {book[1]}"
                           for book in current_books if book[4] > 0]
        current_member_options = [f"{member[0]} - {member[1]}"
                                  for member in current_members]
        book_menu.configure(values=available_books or ["No available books"])
        member_menu.configure(
            values=current_member_options or ["No registered members"])
        book_menu.set(available_books[0] if available_books
                      else "No available books")
        member_menu.set(current_member_options[0] if current_member_options
                        else "No registered members")

    def save_borrow_record():
        book_selection = book_menu.get()
        member_selection = member_menu.get()
        borrow_date = borrow_date_entry.get().strip()
        due_date = due_date_entry.get().strip()

        current_books = get_books()
        current_members = get_members()

        if not current_books:
            messagebox.showwarning("Warning", "No books registered.")
            return
        if not current_members:
            messagebox.showwarning("Warning", "No members registered.")
            return
        if book_selection == "No available books":
            messagebox.showwarning("Warning", "No available books.")
            return
        if member_selection == "No registered members":
            messagebox.showwarning("Warning", "No registered members.")
            return

        try:
            member_id = int(member_selection.split(" - ")[0])
        except (ValueError, IndexError):
            messagebox.showerror("Selection Error",
                                 "Please select a valid member.")
            return

        selected_member = next(
            (m for m in current_members if m[0] == member_id), None)
        if selected_member is None:
            messagebox.showerror("Member Not Found",
                                 "This member no longer exists.")
            refresh_selection_menus()
            return

        # ---- Validate member contact info against the new rules ----
        email = (selected_member[2] or "").strip()
        phone = (selected_member[3] or "").strip()

        if not email or not phone:
            messagebox.showwarning(
                "Missing Contact Information",
                "This member has missing email or phone. "
                "Please update the member's information first.")
            return

        if not re.fullmatch(r"[A-Za-z0-9._%+-]+@gmail\.com", email,
                            flags=re.IGNORECASE):
            messagebox.showwarning(
                "Invalid Email",
                "This member's email must be a valid Gmail address "
                "ending with @gmail.com. Update the member first.")
            return

        if not re.fullmatch(r"09\d{8}", phone):
            messagebox.showwarning(
                "Invalid Phone",
                "This member's phone must be exactly 10 digits and "
                "start with 09. Update the member first.")
            return

        # ---- Validate dates ----
        if not borrow_date or not due_date:
            messagebox.showwarning("Missing Date", "Please enter both dates.")
            return

        try:
            borrow_dt = datetime.strptime(borrow_date, "%Y-%m-%d").date()
            due_dt = datetime.strptime(due_date, "%Y-%m-%d").date()
            today = date.today()

            if borrow_dt != today:
                messagebox.showerror(
                    "Invalid Borrow Date",
                    f"Borrow date must be today's date: {today.isoformat()}.")
                return
            if due_dt <= today:
                messagebox.showerror("Invalid Due Date",
                                     "Due date must be after today.")
                return

            # ---- Save ----
            book_id = int(book_selection.split(" - ")[0])
            borrow_book(book_id, member_id, borrow_date, due_date)
            messagebox.showinfo("Success", "Book borrowed successfully!")
            borrow_date_entry.delete(0, "end")
            due_date_entry.delete(0, "end")
            refresh_selection_menus()
            load_borrow_records()
        except ValueError:
            messagebox.showerror(
                "Invalid Date",
                "Use YYYY-MM-DD format. Example: 2026-12-18.")
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    borrow_button = ctk.CTkButton(form_frame, text="Borrow Book",
                                  command=save_borrow_record, width=180)
    borrow_button.grid(row=2, column=0, columnspan=4, pady=20)

    def return_selected_book():
        if not require_admin("return this book"):
          return 
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("No Selection",
                                   "Please select a record first.")
            return
        values = tree.item(selected[0], "values")
        record_id = int(values[0])
        if values[6] != "Borrowed":
            messagebox.showinfo("Info", "This book is already returned.")
            return
        confirm = messagebox.askyesno(
            "Confirm Return",
            "Are you sure this book has been returned?")
        if confirm:
            try:
                return_book(record_id, date.today().isoformat())
                messagebox.showinfo("Success", "Book returned successfully!")
                load_borrow_records()
                refresh_selection_menus()
            except (ValueError, sqlite3.Error) as error:
                messagebox.showerror("Return Error", str(error))

    return_button = ctk.CTkButton(button_row, text="Return Selected",
                                  command=return_selected_book, width=140)
    return_button.pack(side="left", padx=5)

    def load_borrow_records():
        for row in tree.get_children():
            tree.delete(row)
        records = get_borrow_records()
        for record in records:
            values = ["" if v is None else v for v in record]
            tree.insert("", "end", values=values)

    load_borrow_records()
