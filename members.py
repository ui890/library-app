import customtkinter as ctk
from tkinter import messagebox, ttk
import sqlite3
import re
from admin_auth import require_admin
from functools import wraps

from database import (
    add_member, get_members, update_member,
    delete_member, search_members
)


# ---------- validation rules ----------
def _is_name(v):
    return bool(v) and all(re.fullmatch(r"[A-Z][a-zA-Z]*", w) for w in v.split())

# Per-field format rules (only checked if the field has a value)
FORMAT_RULES = {
    "First Name":  (_is_name, "Invalid First Name",
                    "First name must contain only letters, each word capitalized."),
    "Father Name": (_is_name, "Invalid Father Name",
                    "Father name must contain only letters, each word capitalized."),
    "Email":       (lambda v: re.fullmatch(r"[A-Za-z0-9._%+-]+@gmail\.com", v, re.I),
                    "Invalid Email", "Email must end with @gmail.com."),
    "Phone":       (lambda v: re.fullmatch(r"(09|07)\d{8}", v),
                    "Invalid Phone", "Phone must be 10 digits starting with 09 or 07."),
}

REQUIRED = ("First Name", "Father Name")      # always mandatory
CONTACT  = ("Email", "Phone")                 # at least one mandatory
COLUMNS  = ("ID", "First Name", "Father Name", "Email", "Phone", "Address")


def show_members(main_content):

    for w in main_content.winfo_children():
        w.destroy()

    ctk.CTkLabel(main_content, text="Members Management page",
                 font=("Arial", 24, "bold")).pack(pady=15)

    # ---------- form ----------
    form = ctk.CTkFrame(main_content)
    form.pack(fill="x", padx=20, pady=10)

    layout = {
        "First Name": (0, 0), "Father Name": (0, 2),
        "Email": (1, 0), "Phone": (1, 2),
        "Address": (2, 0),
    }
    entries = {}
    for label, (row, col) in layout.items():
        ctk.CTkLabel(form, text=label).grid(row=row, column=col, padx=10, pady=10)
        e = ctk.CTkEntry(form, width=200,
                         placeholder_text="example@gmail.com" if label == "Email"
                         else ("09XXXXXXXX or 07XXXXXXXX" if label == "Phone"
                               else f"Enter {label.lower()}"))
        e.grid(row=row, column=col + 1, padx=10, pady=10)
        entries[label] = e

    # ---------- search ----------
    search_frame = ctk.CTkFrame(main_content)
    search_frame.pack(fill="x", padx=20, pady=10)
    search_entry = ctk.CTkEntry(search_frame, width=300,
                                placeholder_text="Search by name, email or phone")
    search_entry.pack(side="left", padx=10, pady=10)

    # ---------- table ----------
    table_frame = ctk.CTkFrame(main_content)
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)
    tree = ttk.Treeview(table_frame, columns=COLUMNS, show="headings", height=12)
    for c in COLUMNS:
        tree.heading(c, text=c)
        tree.column(c, width=140, anchor="w")
    tree.pack(fill="both", expand=True, padx=5, pady=5)

    # ---------- buttons ----------
    button_row = ctk.CTkFrame(main_content, fg_color="transparent")
    button_row.pack(fill="x", padx=20, pady=(0, 10))

    selected_id = {"value": None}

    # ================= helpers =================
    def show_error(t, m): messagebox.showerror(t, m)
    def show_warn(t, m):  messagebox.showwarning(t, m)
    def show_info(t, m):  messagebox.showinfo(t, m)

    def safe_db(fn):
        @wraps(fn)
        def wrapper(*a, **k):
            try:
                return fn(*a, **k)
            except sqlite3.IntegrityError:
                show_error("Duplicate Data",
                           "This email or phone number is already used by another member.")
            except sqlite3.Error as e:
                show_error("Database Error", str(e))
        return wrapper

    def get_form():
        return {label: e.get().strip() for label, e in entries.items()}

    def set_form(values):
        for e, v in zip(entries.values(), values):
            e.delete(0, "end")
            if v:
                e.insert(0, v)

    def clear_form():
        for e in entries.values():
            e.delete(0, "end")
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
            show_info("Search", "No members found.")
            return
        for m in members:
            v = ["" if x is None else x for x in m]
            first, _, father = str(v[1]).strip().partition(" ")
            tree.insert("", "end",
                        values=[v[0], first, father if father else "", *v[2:5]])

    def load_members():
        render_members(get_members())

    def search_member():
        kw = search_entry.get().strip()
        render_members(search_members(kw) if kw else get_members())

    def edit_selected():
        sel = tree.selection()
        if not sel:
            return show_warn("No Selection", "Please select a member row first.")
        v = tree.item(sel[0], "values")
        selected_id["value"] = int(v[0])
        set_form(v[1:])
        register_button.configure(text="Update Member")

    @safe_db
    def delete_selected():
        sel = tree.selection()
        if not sel:
            return show_warn("No Selection", "Please select a member row first.")
        v = tree.item(sel[0], "values")
        mid = int(v[0])
        name = f"{v[1]} {v[2]}".strip()
        if not messagebox.askyesno("Confirm Delete", f"Delete '{name}'?"):
            return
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
                add_member(full_name, email, phone, address, father_name)
                messagebox.showinfo("Success",
                                    "Member registered successfully!")
            else:
                if not require_admin("update this member"):
                    return
                update_member(selected_id["value"], full_name, email,
                              phone, address, father_name)
                messagebox.showinfo("Success", "Member updated successfully!")
            clear_form()
            load_members()
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))
       

    def validate(values):
        # 1. Always-required fields
        for label in REQUIRED:
            if not values[label]:
                return show_warn(f"Missing {label}",
                                 f"Please enter the member's {label.lower()}.") or False
        # 2. At least one contact method
        if not any(values[c] for c in CONTACT):
            return show_warn("Missing Contact",
                             "Please enter at least an email or a phone number.") or False
        # 3. Format check for any field that has a value
        for label, (check, title, msg) in FORMAT_RULES.items():
            v = values[label]
            if v and not check(v):
                return show_warn(title, msg) or False
        return True

    def is_duplicate(values):
        email, phone = values["Email"].lower(), values["Phone"]
        for m in get_members():
            if selected_id["value"] is not None and m[0] == selected_id["value"]:
                continue
            if email and (m[2] or "").strip().lower() == email:
                show_error("Duplicate Email", "This email is already registered.")
                return True
            if phone and (m[3] or "").strip() == phone:
                show_error("Duplicate Phone", "This phone number is already registered.")
                return True
        return False

    @safe_db
    def register_member():
        values = get_form()
        if not validate(values) or is_duplicate(values):
            return
        full_name = f"{values['First Name']} {values['Father Name']}"
        if selected_id["value"] is None:
            add_member(full_name, values["Email"], values["Phone"], values["Address"])
            show_info("Success", "Member registered successfully!")
        else:
            update_member(selected_id["value"], full_name,
                          values["Email"], values["Phone"], values["Address"])
            show_info("Success", "Member updated successfully!")
        clear_form()
        load_members()

    # ================= buttons =================
    register_button = ctk.CTkButton(form, text="Register Member", command=register_member)
    register_button.grid(row=3, column=0, columnspan=4, pady=15)

    for text, cmd, frame, color in [
        ("Edit Selected",   edit_selected,   button_row, None),
        ("Delete Selected", delete_selected, button_row, "red"),
        ("Search",          search_member,   search_frame, None),
        ("Show All",        load_members,    search_frame, None),
    ]:
        ctk.CTkButton(frame, text=text, command=cmd, width=120,
                      fg_color=color if color else ctk.ThemeManager.theme["CTkButton"]["fg_color"]
                      ).pack(side="left", padx=5, pady=10)

    load_members()
