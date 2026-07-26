import tkinter as tk
from tkinter import ttk, messagebox

class ToolTip:
    """Helper to display tooltips on Canvas hover."""
    def __init__(self, widget):
        self.widget = widget
        self.tipwindow = None

    def showtip(self, text, x_root, y_root):
        if self.tipwindow or not text:
            return
        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(1)
        tw.wm_geometry(f"+{x_root + 15}+{y_root + 10}")
        
        label = tk.Label(
            tw, text=text, justify=tk.LEFT,
            background="#2a2a35", foreground="#eeeeee",
            relief=tk.SOLID, borderwidth=1,
            font=("Segoe UI", 9, "normal"), padx=8, pady=6
        )
        label.pack()

    def hidetip(self):
        tw = self.tipwindow
        self.tipwindow = None
        if tw:
            tw.destroy()


class MetricCard(tk.Frame):
    """Highlight container card showing a specific scheduling average metric."""
    def __init__(self, parent, title, highlight_color, colors_dict):
        super().__init__(parent, bg=colors_dict["card"], bd=1, relief="solid", highlightbackground=colors_dict["border"])
        self.pack_propagate(True)
        
        tk.Label(self, text=title, bg=colors_dict["card"], fg=colors_dict["text_sub"], font=("Segoe UI", 10)).pack(pady=(10, 2))
        self.value_lbl = tk.Label(self, text="0.00 ms", bg=colors_dict["card"], fg=highlight_color, font=("Segoe UI", 18, "bold"))
        self.value_lbl.pack(pady=(0, 10))

    def update_value(self, val):
        self.value_lbl.config(text=f"{val:.2f} ms")


class ProcessInputForm(tk.Frame):
    """Sidebar form containing entry boxes to add scheduling processes."""
    def __init__(self, parent, on_add_callback, colors_dict):
        super().__init__(parent, bg=colors_dict["card"])
        self.on_add_callback = on_add_callback
        self.colors = colors_dict
        
        ttk.Label(self, text="ADD NEW PROCESS", style="CardHeading.TLabel").pack(anchor="w", pady=(0, 6))
        
        # Compact 2-column Grid layout to save height
        grid = tk.Frame(self, bg=colors_dict["card"])
        grid.pack(fill="x", pady=2)
        
        # Row 0: PID & AT
        tk.Label(grid, text="PID:", bg=colors_dict["card"], fg=colors_dict["text_sub"], font=("Segoe UI", 9)).grid(row=0, column=0, sticky="w", pady=2)
        self.pid_entry = tk.Entry(grid, bg=colors_dict["bg"], fg=colors_dict["text"], insertbackground=colors_dict["text"], bd=1, relief="flat", font=("Segoe UI", 9), width=8)
        self.pid_entry.grid(row=0, column=1, sticky="ew", padx=(5, 10), pady=2)
        
        tk.Label(grid, text="AT:", bg=colors_dict["card"], fg=colors_dict["text_sub"], font=("Segoe UI", 9)).grid(row=0, column=2, sticky="w", pady=2)
        self.arrival_entry = tk.Entry(grid, bg=colors_dict["bg"], fg=colors_dict["text"], insertbackground=colors_dict["text"], bd=1, relief="flat", font=("Segoe UI", 9), width=8)
        self.arrival_entry.grid(row=0, column=3, sticky="ew", padx=(5, 0), pady=2)
        
        # Row 1: BT & Priority
        tk.Label(grid, text="BT:", bg=colors_dict["card"], fg=colors_dict["text_sub"], font=("Segoe UI", 9)).grid(row=1, column=0, sticky="w", pady=2)
        self.burst_entry = tk.Entry(grid, bg=colors_dict["bg"], fg=colors_dict["text"], insertbackground=colors_dict["text"], bd=1, relief="flat", font=("Segoe UI", 9), width=8)
        self.burst_entry.grid(row=1, column=1, sticky="ew", padx=(5, 10), pady=2)
        
        tk.Label(grid, text="Prio:", bg=colors_dict["card"], fg=colors_dict["text_sub"], font=("Segoe UI", 9)).grid(row=1, column=2, sticky="w", pady=2)
        self.priority_entry = tk.Entry(grid, bg=colors_dict["bg"], fg=colors_dict["text"], insertbackground=colors_dict["text"], bd=1, relief="flat", font=("Segoe UI", 9), width=8)
        self.priority_entry.grid(row=1, column=3, sticky="ew", padx=(5, 0), pady=2)
        
        grid.columnconfigure(1, weight=1)
        grid.columnconfigure(3, weight=1)
        
        # Add Button
        self.add_btn = tk.Button(
            self, text="+ Add Process", bg=colors_dict["accent"], fg=colors_dict["bg"],
            activebackground="#00e8f2", activeforeground=colors_dict["bg"],
            font=("Segoe UI", 10, "bold"), bd=0, relief="flat", cursor="hand2",
            padx=10, pady=5, command=self.submit
        )
        self.add_btn.pack(fill="x", pady=6)

    def submit(self):
        pid = self.pid_entry.get().strip()
        at = self.arrival_entry.get().strip()
        bt = self.burst_entry.get().strip()
        prio = self.priority_entry.get().strip()
        
        self.on_add_callback(pid, at, bt, prio)

    def set_pid_suggestion(self, suggestion_pid):
        self.pid_entry.delete(0, tk.END)
        self.pid_entry.insert(0, suggestion_pid)
        self.arrival_entry.delete(0, tk.END)
        self.arrival_entry.insert(0, "0")
        self.burst_entry.delete(0, tk.END)
        self.priority_entry.delete(0, tk.END)
        self.priority_entry.insert(0, "0")
