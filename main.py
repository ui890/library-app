import customtkinter as ctk

from database import create_tables
import settings
from navigation import create_navigation, show_page

# create tables FIRST — before anything tries to read the database
create_tables()

# main application
app = ctk.CTk()
app.title(settings.APP_TITLE)
app.geometry(f"{settings.APP_WIDTH}x{settings.APP_HEIGHT}")
app.minsize(900, 600)

# main layout
app.grid_columnconfigure(1, weight=1)
app.grid_rowconfigure(0, weight=1)

# sidebar
sidebar = ctk.CTkFrame(app, width=220)
sidebar.grid(row=0, column=0, sticky="nsew")
sidebar.grid_propagate(False)

# main content
main_content = ctk.CTkFrame(app)
main_content.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)

# create navigation
create_navigation(sidebar, main_content)

# open dashboard at startup
show_page(main_content, "Dashboard")

# Run application
app.mainloop()