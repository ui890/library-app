import customtkinter as ctk
from tkinter import messagebox
from tkinter import ttk
import sqlite3
import re
from admin_auth import require_admin

from database import (add_member, get_members, update_member,
                      delete_member, search_members)


def show_members(main_content):
    for widget in main_content.winfo_children():
        widget.destroy()

    title_label = ctk.CTkLabel(main_content, text="Members Management page",
                               font=("Arial", 24, "bold"))
    title_label.pack(pady=15)

    form_frame = ctk.CTkFrame(main_content)
    form_frame.pack(fill="x", padx=20, pady=10)

    ctk.CTkLabel(form_frame, text="Full Name").grid(row=0, column=0,
                                                    padx=10, pady=10)
    name_entry = ctk.CTkEntry(form_frame, placeholder_text="Enter full name",
                               width=200)
    name_entry.grid(row=0, column=1, padx=10, pady=10)

    ctk.CTkLabel(form_frame, text="Email").grid(row=0, column=2,
                                                padx=10, pady=10)
    email_entry = ctk.CTkEntry(form_frame, placeholder_text="example@gmail.com",
                                width=200)
    email_entry.grid(row=0, column=3, padx=10, pady=10)

    ctk.CTkLabel(form_frame, text="Phone").grid(row=1, column=0,
                                                padx=10, pady=10)
    phone_entry = ctk.CTkEntry(form_frame, placeholder_text="09XXXXXXXX",
                               width=200)
    phone_entry.grid(row=1, column=1, padx=10, pady=10)

    ctk.CTkLabel(form_frame, text="Address").grid(row=1, column=2,
                                                  padx=10, pady=10)
    address_entry = ctk.CTkEntry(form_frame, placeholder_text="Enter address",
                                 width=200)
    address_entry.grid(row=1, column=3, padx=10, pady=10)

    search_frame = ctk.CTkFrame(main_content)
    search_frame.pack(fill="x", padx=20, pady=10)
    search_entry = ctk.CTkEntry(
        search_frame,
        placeholder_text="Search by name, email or phone",
        width=300
    )
    search_entry.pack(side="left", padx=10, pady=10)

    # Treeview table
    table_frame = ctk.CTkFrame(main_content)
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    columns = ("ID", "Full Name", "Email", "Phone", "Address")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                        height=12)
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=140, anchor="w")
    tree.pack(fill="both", expand=True, padx=5, pady=5)

    button_row = ctk.CTkFrame(main_content, fg_color="transparent")
    button_row.pack(fill="x", padx=20, pady=(0, 10))

    selected_id = {"value": None}

    def clear_form():
        for entry in (name_entry, email_entry, phone_entry, address_entry):
            entry.delete(0, "end")
        selected_id["value"] = None
        register_button.configure(text="Register Member")

    def edit_selected():
        if not require_admin("edit this member"):
            return
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("No Selection",
                                   "Please select a member row first.")
            return
        values = tree.item(selected[0], "values")
        selected_id["value"] = int(values[0])
        for entry, value in zip(
                (name_entry, email_entry, phone_entry, address_entry),
                values[1:5]):
            entry.delete(0, "end")
            if value:
                entry.insert(0, value)
        register_button.configure(text="Update Member")

    def delete_selected():
        if not require_admin("edit this member"):
                    return
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("No Selection",
                                   "Please select a member row first.")
            return
        values = tree.item(selected[0], "values")
        member_id = int(values[0])
        if not messagebox.askyesno("Confirm Delete",
                                   f"Delete '{values[1]}'?"):
            return
        try:
            delete_member(member_id)
            if selected_id["value"] == member_id:
                clear_form()
            messagebox.showinfo("Success", "Member deleted successfully!")
            load_members()
        except ValueError as error:
            messagebox.showerror("Cannot Delete", str(error))
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    edit_button = ctk.CTkButton(button_row, text="Edit Selected",
                                command=edit_selected, width=120)
    edit_button.pack(side="left", padx=5)
    delete_button = ctk.CTkButton(button_row, text="Delete Selected",
                                  command=delete_selected, width=120,
                                  fg_color="red")
    delete_button.pack(side="left", padx=5)

    def render_members(members):
        for row in tree.get_children():
            tree.delete(row)
        if not members:
            messagebox.showinfo("Search", "No members found.")
            return
        for member in members:
            values = ["" if v is None else v for v in member]
            tree.insert("", "end", values=values)

    def load_members():
        render_members(get_members())

    def search_member():
        render_members(search_members(search_entry.get().strip()))

    def register_member():
        full_name = name_entry.get().strip()
        email = email_entry.get().strip()
        phone = phone_entry.get().strip()
        address = address_entry.get().strip()

        # 1. Required fields
        if not full_name:
            messagebox.showwarning("Missing Name",
                                   "Please enter the member's full name.")
            return
        if not email:
            messagebox.showwarning("Missing Email",
                                   "Please enter the member's email.")
            return
        if not phone:
            messagebox.showwarning("Missing Phone",
                                   "Please enter the member's phone number.")
            return

        # 2. Email must be a Gmail address
        if not re.fullmatch(r"[A-Za-z0-9._%+-]+@gmail\.com", email,
                            flags=re.IGNORECASE):
            messagebox.showwarning(
                "Invalid Email",
                "Email must be a valid Gmail address ending with @gmail.com.")
            return

        # 3. Phone must be exactly 10 digits and start with 09
        if not re.fullmatch(r"09\d{8}", phone):
            messagebox.showwarning(
                "Invalid Phone",
                "Phone number must be exactly 10 digits and start with 09.")
            return

        # 4. Check duplicates before touching the database
        try:
            existing_members = get_members()
            for member in existing_members:
                member_id = member[0]
                member_email = (member[2] or "").strip().lower()
                member_phone = (member[3] or "").strip()

                # Skip the member we are currently editing
                if selected_id["value"] is not None and member_id == selected_id["value"]:
                    continue

                if member_email == email.lower():
                    messagebox.showerror(
                        "Duplicate Email",
                        "This email is already registered to another member.")
                    return
                if member_phone == phone:
                    messagebox.showerror(
                        "Duplicate Phone",
                        "This phone number is already registered to another member.")
                    return
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))
            return

        # 5. Save
        try:
            if selected_id["value"] is None:
                add_member(full_name, email, phone, address)
                messagebox.showinfo("Success",
                                    "Member registered successfully!")
            else:
                if not require_admin("update this member"):
                    return
                update_member(selected_id["value"], full_name, email,
                              phone, address)
                messagebox.showinfo("Success", "Member updated successfully!")
            clear_form()
            load_members()
        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate Data",
                "This email or phone number is already used by another member.")
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    register_button = ctk.CTkButton(form_frame, text="Register Member",
                                    command=register_member)
    register_button.grid(row=2, column=0, columnspan=4, pady=15)

    ctk.CTkButton(search_frame, text="Search",
                  command=search_member).pack(side="left", padx=5, pady=10)
    ctk.CTkButton(search_frame, text="Show All",
                  command=load_members).pack(side="left", padx=5, pady=10)

    load_members()