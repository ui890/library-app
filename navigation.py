import customtkinter as ctk
from dashboard import show_dashboard
from books import show_books
from members import show_members
from borrow_books import show_borrow_books
from return_books import show_return_books
from settings_page import show_settings
from admin_page import show_admin

def show_page(main_content, page_name):
    for widget in main_content.winfo_children():
        widget.destroy()

    if page_name == "Dashboard":
        show_dashboard(main_content)
    elif page_name == "Books":
        show_books(main_content)
    elif page_name == "Members":
        show_members(main_content)
    elif page_name == "Borrow Books":
        show_borrow_books(main_content)
    elif page_name == "Return Books":
        show_return_books(main_content)
    elif page_name == "Settings":
        show_settings(main_content)
    elif page_name == "Admin":
        show_admin(main_content)

def create_navigation(sidebar, main_content):
    logo = ctk.CTkLabel(sidebar, text="📚 MY LIBRARY",
                        font=("Arial Black", 22, "bold"))
    logo.pack(pady=30)

    buttons = ["Dashboard", "Books", "Members", "Borrow Books",
               "Return Books", "Settings", "Admin"]

    for name in buttons:
        button = ctk.CTkButton(
            sidebar, text=name, height=40, font=("Times New Roman", 15),
            command=lambda page=name: show_page(main_content, page)
        )
        button.pack(fill="x", padx=20, pady=8)
