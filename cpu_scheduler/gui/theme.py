import tkinter as tk
from tkinter import ttk

# Modern dark mode palette configurations
THEME_COLORS = {
    "bg": "#121214",           # Root Background
    "card": "#1e1e24",         # Card / Frame Background
    "text": "#eeeeee",         # Primary Text
    "text_sub": "#b0b0b5",     # Subtitle Text
    "accent": "#00adb5",       # Electric Teal Accent
    "border": "#2d2d38",       # Subtle borders
    "idle": "#393e46",         # Idle CPU block
    "green": "#21bf73",        # Waiting time highlight
    "blue": "#007fff",         # Turnaround time highlight
    "purple": "#8a2387",       # Response time highlight
}

COLOR_PALETTE = [
    "#00dbde", "#fc00ff", "#00ff87", "#ff9a9e", "#a1c4fd",
    "#fbc2eb", "#fad0c4", "#84fab0", "#a6c0fe", "#fccb90",
    "#e2ebf0", "#c3cfe2", "#d4fc79", "#96e6a1"
]

def setup_ttk_styles(colors):
    style = ttk.Style()
    style.theme_use('clam')
    
    # Base configuration
    style.configure('.', background=colors["bg"], foreground=colors["text"])
    
    # Frame styles
    style.configure('TFrame', background=colors["bg"])
    style.configure('Card.TFrame', background=colors["card"], relief='flat')
    
    # Label styles
    style.configure('TLabel', background=colors["bg"], foreground=colors["text"], font=('Segoe UI', 10))
    style.configure('Card.TLabel', background=colors["card"], foreground=colors["text"], font=('Segoe UI', 10))
    style.configure('Heading.TLabel', background=colors["bg"], foreground=colors["accent"], font=('Segoe UI', 15, 'bold'))
    style.configure('CardHeading.TLabel', background=colors["card"], foreground=colors["accent"], font=('Segoe UI', 12, 'bold'))
    style.configure('Subheading.TLabel', background=colors["bg"], foreground=colors["text_sub"], font=('Segoe UI', 10, 'italic'))
    
    # Combobox
    style.configure('TCombobox', background=colors["card"], fieldbackground=colors["card"], foreground=colors["text"])
    style.map('TCombobox', fieldbackground=[('readonly', colors["card"])], foreground=[('readonly', colors["text"])])
    
    # Notebook
    style.configure('TNotebook', background=colors["bg"], borderwidth=0)
    style.configure('TNotebook.Tab', background=colors["card"], foreground=colors["text_sub"], font=('Segoe UI', 10, 'bold'), padding=(15, 6))
    style.map('TNotebook.Tab',
              background=[('selected', colors["accent"])],
              foreground=[('selected', colors["bg"])])
    
    # Treeview
    style.configure('Treeview',
                     background=colors["card"],
                     fieldbackground=colors["card"],
                     foreground=colors["text"],
                     rowheight=28,
                     font=('Segoe UI', 10),
                     borderwidth=0)
    style.configure('Treeview.Heading',
                     background="#2a2a35",
                     foreground=colors["text"],
                     font=('Segoe UI', 10, 'bold'),
                     relief='flat')
    style.map('Treeview',
              background=[('selected', colors["accent"])],
              foreground=[('selected', colors["bg"])])
