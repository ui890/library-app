import customtkinter as ctk
from database import (get_total_books, get_total_members,
                      get_borrowed_books, get_available_books)


def show_dashboard(main_content):
    for widget in main_content.winfo_children():
        widget.destroy()

    total_books = get_total_books()
    total_members = get_total_members()
    borrowed_books = get_borrowed_books()
    available_books = get_available_books()

    welcome_label = ctk.CTkLabel(
        main_content,
        text="Welcome to Library Management System",
        font=("Times New Roman", 26, "bold")
    )
    welcome_label.pack(pady=(25, 5))

    subtitle = ctk.CTkLabel(
        main_content,
        text="Manage your library activities in one place.",
        font=("Times New Roman", 18)
    )
    subtitle.pack(pady=(0, 20))

    stats_frame = ctk.CTkFrame(main_content)
    stats_frame.pack(fill="x", padx=20, pady=20)

    statistics = [
        ("Total Books", total_books),
        ("Total Members", total_members),
        ("Borrowed Books", borrowed_books),
        ("Available Books", available_books)
    ]
    card_colors = ["#1F6AA5", "#2E8B57", "#B8860B", "#6A5ACD"]

    for index, (name, value) in enumerate(statistics):
        card = ctk.CTkFrame(stats_frame, width=180, height=120,
                            fg_color=card_colors[index], corner_radius=15)
        card.pack(side="left", expand=True, fill="both", padx=8, pady=15)
        card.pack_propagate(False)
        label = ctk.CTkLabel(card, text=name, font=("Times New Roman", 18))
        label.pack(pady=(20, 5))
        number = ctk.CTkLabel(card, text=str(value),
                              font=("Arial", 28, "bold"))
        number.pack()