import customtkinter as ctk
from tkinter import messagebox
from tkinter import ttk
from datetime import date

from database import get_borrow_records, get_books, get_members, return_book


def show_return_books(main_content, search_keyword=""):
    for widget in main_content.winfo_children():
        widget.destroy()

    title_label = ctk.CTkLabel(main_content,
                               text="Return Books Management",
                               font=("Times New Roman", 26, "bold"))
    title_label.pack(pady=20)

    search_entry = ctk.CTkEntry(
        main_content,
        placeholder_text="Search by book title or member name...",
        width=350
    )
    search_entry.pack(pady=10)
    ctk.CTkButton(
        main_content, text="Search", width=100,
        command=lambda: show_return_books(
            main_content, search_entry.get().strip())
    ).pack(pady=5)
    if search_keyword:
        search_entry.insert(0, search_keyword)

    # Treeview table
    table_frame = ctk.CTkFrame(main_content)
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    columns = ("ID", "Book Title", "Member Name", "Borrow Date",
               "Due Date", "Status")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                        height=12)
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=130, anchor="w")
    tree.pack(fill="both", expand=True, padx=5, pady=5)

    button_row = ctk.CTkFrame(main_content, fg_color="transparent")
    button_row.pack(fill="x", padx=20, pady=(0, 10))

    def process_return():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("No Selection",
                                   "Please select a record first.")
            return
        values = tree.item(selected[0], "values")
        record_id = int(values[0])
        if values[5] != "Borrowed":
            messagebox.showinfo("Info",
                                "This record is not currently borrowed.")
            return
        confirm = messagebox.askyesno(
            "Confirm Return",
            f"Return '{values[1]}' borrowed by '{values[2]}'?")
        if confirm:
            try:
                return_book(record_id, date.today().isoformat())
                messagebox.showinfo("Success", "Book returned successfully!")
                show_return_books(main_content)
            except ValueError as error:
                messagebox.showerror("Error", str(error))

    return_button = ctk.CTkButton(button_row, text="Return Selected",
                                  command=process_return, width=140)
    return_button.pack(side="left", padx=5)

    books = {book[0]: book[1] for book in get_books()}
    members = {member[0]: member[1] for member in get_members()}

    keyword = (search_keyword or "").lower()
    records = [
        record for record in get_borrow_records()
        if keyword in books.get(record[1], "").lower()
        or keyword in members.get(record[2], "").lower()
    ]

    if not records:
        messagebox.showinfo("Search", "No records found.")
        return

    for record in records:
        record_id = record[0]
        book_id = record[1]
        member_id = record[2]
        borrow_date = record[3]
        due_date = record[4]
        status = record[6]
        tree.insert("", "end", values=(
            record_id,
            books.get(book_id, "Unknown Book"),
            members.get(member_id, "Unknown Member"),
            borrow_date,
            due_date,
            status
        ))