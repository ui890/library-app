import customtkinter as ctk
from tkinter import messagebox, simpledialog

from admin_auth import has_admin_password, set_admin_password, verify_admin_password


def show_admin(main_content):
    for widget in main_content.winfo_children():
        widget.destroy()

    ctk.CTkLabel(main_content, text="Administrator Settings",
                 font=("Times New Roman", 28, "bold")).pack(pady=(25, 12))
    panel = ctk.CTkFrame(main_content)
    panel.pack(fill="x", padx=35, pady=15)

    if has_admin_password():
        status = "An administrator password is configured. Protected edit and delete actions require it."
        button_text = "Change Admin Password"
    else:
        status = "No administrator password is set. Create one to protect editing and deletion."
        button_text = "Create Admin Password"

    ctk.CTkLabel(panel, text=status, wraplength=650,
                 font=("Times New Roman", 15)).pack(padx=20, pady=20)

    def configure_password():
        if has_admin_password():
            current = simpledialog.askstring("Verify Admin", "Enter current admin password:", show="*")
            if current is None:
                return
            if not verify_admin_password(current):
                messagebox.showerror("Access Denied", "Current password is incorrect.")
                return
        new_password = simpledialog.askstring("New Admin Password", "Enter new password (at least 8 characters):", show="*")
        if new_password is None:
            return
        confirm = simpledialog.askstring("Confirm Password", "Re-enter the new password:", show="*")
        if confirm is None:
            return
        if new_password != confirm:
            messagebox.showerror("Password Mismatch", "The passwords do not match.")
            return
        try:
            set_admin_password(new_password)
            messagebox.showinfo("Success", "Administrator password saved successfully.")
            show_admin(main_content)
        except ValueError as error:
            messagebox.showerror("Invalid Password", str(error))

    ctk.CTkButton(panel, text=button_text, command=configure_password,
                  width=220, height=40).pack(pady=(0, 20))

    ctk.CTkLabel(main_content,
                 text="Keep this password private. Passwords are stored as a salted hash, not as plain text.",
                 wraplength=700, text_color="gray",
                 font=("Times New Roman", 12)).pack(pady=10)
