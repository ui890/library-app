import customtkinter as ctk
from tkinter import messagebox, ttk
import sqlite3
import re

from database import (
    add_member, get_members, update_member,
    delete_member, search_members
)


def show_members(main_content):

    for widget in main_content.winfo_children():
        widget.destroy()

    ctk.CTkLabel(
        main_content,
        text="Members Management page",
        font=("Arial", 24, "bold")
    ).pack(pady=15)

    # ================= FORM FRAME =================
    form_frame = ctk.CTkFrame(main_content)
    form_frame.pack(fill="x", padx=20, pady=10)

    fields = [
        ("First Name", "Enter first name", 0, 0),
        ("Father Name", "Enter father name", 0, 2),
        ("Email", "example@gmail.com", 1, 0),
        ("Phone", "09XXXXXXXX", 1, 2),
        ("Address", "Enter address", 2, 0),
    ]

    entries = {}
    for label, placeholder, row, col in fields:
        ctk.CTkLabel(form_frame, text=label).grid(
            row=row, column=col, padx=10, pady=10
        )
        entry = ctk.CTkEntry(form_frame, placeholder_text=placeholder, width=200)
        entry.grid(row=row, column=col + 1, padx=10, pady=10)
        entries[label] = entry

    # ================= SEARCH FRAME =================
    search_frame = ctk.CTkFrame(main_content)
    search_frame.pack(fill="x", padx=20, pady=10)

    search_entry = ctk.CTkEntry(
        search_frame,
        placeholder_text="Search by name, email or phone",
        width=300
    )
    search_entry.pack(side="left", padx=10, pady=10)

    # ================= TABLE =================
    table_frame = ctk.CTkFrame(main_content)
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    columns = ("ID", "First Name", "Father Name", "Email", "Phone", "Address")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=140, anchor="w")

    tree.pack(fill="both", expand=True, padx=5, pady=5)

    # ================= BUTTON FRAME =================
    button_row = ctk.CTkFrame(main_content, fg_color="transparent")
    button_row.pack(fill="x", padx=20, pady=(0, 10))

    selected_id = {"value": None}

    def clear_form():
        for entry in entries.values():
            entry.delete(0, "end")
        selected_id["value"] = None
        register_button.configure(text="Register Member")

    def render_members(members):
        for row in tree.get_children():
            tree.delete(row)

        if not members:
            messagebox.showinfo("Search", "No members found.")
            return

        for member in members:
            values = ["" if v is None else v for v in member]
            full_name = str(values[1]).strip()
            first_name, separator, father_name = full_name.partition(" ")
            display_values = [
                values[0], first_name,
                father_name if separator else "",
                *values[2:5]
            ]
            tree.insert("", "end", values=display_values)

    def load_members():
        render_members(get_members())

    def search_member():
        keyword = search_entry.get().strip()
        if not keyword:
            load_members()
            return
        render_members(search_members(keyword))

    def edit_selected():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a member row first.")
            return

        values = tree.item(selected[0], "values")
        selected_id["value"] = int(values[0])

        for entry, value in zip(entries.values(), values[1:]):
            entry.delete(0, "end")
            if value:
                entry.insert(0, value)

        register_button.configure(text="Update Member")

    def delete_selected():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a member row first.")
            return

        values = tree.item(selected[0], "values")
        member_id = int(values[0])
        full_name = f"{values[1]} {values[2]}".strip()

        if not messagebox.askyesno("Confirm Delete", f"Delete '{full_name}'?"):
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

    def register_member():
        first_name = entries["First Name"].get().strip()
        father_name = entries["Father Name"].get().strip()
        email = entries["Email"].get().strip()
        phone = entries["Phone"].get().strip()
        address = entries["Address"].get().strip()

        # First name required
        if not first_name:
            messagebox.showwarning(
                "Missing First Name",
                "Please enter the member's first name."
            )
            return

        # Father name required
        if not father_name:
            messagebox.showwarning(
                "Missing Father Name",
                "Please enter the member's father name."
            )
            return

        # At least one contact method required
        if not email and not phone:
            messagebox.showwarning(
                "Missing Contact",
                "Please enter at least an email or a phone number."
            )
            return

        # Validate email only if provided
        if email and not re.fullmatch(
            r"[A-Za-z0-9._%+-]+@gmail\.com", email, flags=re.IGNORECASE
        ):
            messagebox.showwarning(
                "Invalid Email",
                "Email must be a valid Gmail address ending with @gmail.com."
            )
            return

        # Validate phone only if provided
        if phone and not re.fullmatch(r"09\d{8}", phone):
            messagebox.showwarning(
                "Invalid Phone",
                "Phone number must be exactly 10 digits and start with 09."
            )
            return

        full_name = f"{first_name} {father_name}"

        # Duplicate check (only for non-empty values)
        try:
            for member in get_members():
                member_id = member[0]
                member_email = (member[2] or "").strip().lower()
                member_phone = (member[3] or "").strip()

                if selected_id["value"] is not None and member_id == selected_id["value"]:
                    continue

                if email and member_email == email.lower():
                    messagebox.showerror(
                        "Duplicate Email",
                        "This email is already registered to another member."
                    )
                    return

                if phone and member_phone == phone:
                    messagebox.showerror(
                        "Duplicate Phone",
                        "This phone number is already registered to another member."
                    )
                    return
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))
            return

        # Save or update
        try:
            if selected_id["value"] is None:
                add_member(full_name, email, phone, address)
                messagebox.showinfo("Success", "Member registered successfully!")
            else:
                update_member(selected_id["value"], full_name, email, phone, address)
                messagebox.showinfo("Success", "Member updated successfully!")

            clear_form()
            load_members()
        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate Data",
                "This email or phone number is already used by another member."
            )
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    # ================= BUTTONS =================
    register_button = ctk.CTkButton(form_frame, text="Register Member", command=register_member)
    register_button.grid(row=3, column=0, columnspan=4, pady=15)

    ctk.CTkButton(button_row, text="Edit Selected", command=edit_selected, width=120).pack(side="left", padx=5)
    ctk.CTkButton(button_row, text="Delete Selected", command=delete_selected, width=120, fg_color="red").pack(side="left", padx=5)
    ctk.CTkButton(search_frame, text="Search", command=search_member).pack(side="left", padx=5, pady=10)
    ctk.CTkButton(search_frame, text="Show All", command=load_members).pack(side="left", padx=5, pady=10)

    load_members()
