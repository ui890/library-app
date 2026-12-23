import customtkinter as ctk


def show_settings(main_content):
    for widget in main_content.winfo_children():
        widget.destroy()

    title_label = ctk.CTkLabel(main_content, text="Settings",
                               font=("Arial", 28, "bold"))
    title_label.pack(pady=25)

    appearance_frame = ctk.CTkFrame(main_content)
    appearance_frame.pack(fill="x", padx=30, pady=15)
    appearance_label = ctk.CTkLabel(appearance_frame,
                                    text="Appearance Settings",
                                    font=("Arial", 20, "bold"))
    appearance_label.pack(anchor="w", padx=20, pady=15)
    mode_label = ctk.CTkLabel(appearance_frame,
                              text="Choose Appearance Mode:",
                              font=("Arial", 14))
    mode_label.pack(anchor="w", padx=20, pady=5)

    def change_appearance_mode(new_mode):
        ctk.set_appearance_mode(new_mode)

    mode_menu = ctk.CTkOptionMenu(appearance_frame,
                                  values=["Dark", "Light", "System"],
                                  command=change_appearance_mode)
    mode_menu.set("Dark")
    mode_menu.pack(anchor="w", padx=20, pady=10)
    about_label = ctk.CTkLabel(
        main_content,
        text="About Library Management System",
        font=("Arial", 18, "bold")
    )
    about_label.pack(pady=20)
