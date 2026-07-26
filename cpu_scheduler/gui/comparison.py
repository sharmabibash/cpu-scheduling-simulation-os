import tkinter as tk
from tkinter import ttk
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

class ComparisonWidget(tk.Frame):
    """Encapsulates the performance comparison table and Matplotlib chart in a vertical stack."""
    def __init__(self, parent, colors_dict):
        super().__init__(parent, bg=colors_dict["bg"])
        self.colors = colors_dict
        self.create_widgets()

    def create_widgets(self):
        # Configure grid for 1 column, 2 rows (table on top, plot on bottom)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=0)  # Comparison Matrix table (fixed height)
        self.rowconfigure(1, weight=1)  # Matplotlib bar chart (stretches vertically)
        
        # 1. Top Card: Performance Matrix Table
        left_box = tk.Frame(self, bg=self.colors["card"], bd=1, relief="solid", highlightbackground=self.colors["border"])
        left_box.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        
        lbl_box = tk.Frame(left_box, bg="#1e1e24", padx=15, pady=6)
        lbl_box.pack(fill="x")
        tk.Label(lbl_box, text="Performance Comparison Matrix", bg="#1e1e24", fg=self.colors["accent"], font=("Segoe UI", 10, "bold")).pack(side="left")
        
        matrix_container = tk.Frame(left_box, bg=self.colors["card"])
        matrix_container.pack(fill="both", expand=True, padx=15, pady=8)
        
        # Sized height=6 to stay compact
        self.compare_tree = ttk.Treeview(matrix_container, columns=("Algo", "AvgWT", "AvgTAT", "AvgRT"), show="headings", height=6)
        self.compare_tree.heading("Algo", text="Algorithm")
        self.compare_tree.heading("AvgWT", text="Avg Waiting")
        self.compare_tree.heading("AvgTAT", text="Avg Turnaround")
        self.compare_tree.heading("AvgRT", text="Avg Response")
        
        for col in ("Algo", "AvgWT", "AvgTAT", "AvgRT"):
            self.compare_tree.column(col, anchor="center", width=95)
            
        self.compare_tree.pack(fill="both", expand=True)
        
        # 2. Bottom Card: Matplotlib Chart (stretches to fill vertical height)
        right_box = tk.Frame(self, bg=self.colors["card"], bd=1, relief="solid", highlightbackground=self.colors["border"])
        right_box.grid(row=1, column=0, sticky="nsew")
        
        plot_lbl_box = tk.Frame(right_box, bg="#1e1e24", padx=15, pady=6)
        plot_lbl_box.pack(fill="x")
        tk.Label(plot_lbl_box, text="Performance Bar Graph", bg="#1e1e24", fg=self.colors["accent"], font=("Segoe UI", 10, "bold")).pack(side="left")
        
        self.plot_frame = tk.Frame(right_box, bg=self.colors["card"])
        self.plot_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        # Sized to stretch dynamically
        self.figure = Figure(figsize=(5, 3.5), dpi=100)
        self.canvas_plot = FigureCanvasTkAgg(self.figure, master=self.plot_frame)
        self.canvas_plot.get_tk_widget().pack(fill="both", expand=True)

    def load_comparison_data(self, dataset, stats, rr_quantum):
        # Clear Table
        for item in self.compare_tree.get_children():
            self.compare_tree.delete(item)
            
        # Re-populate table
        for item in dataset:
            self.compare_tree.insert("", tk.END, values=item)
            
        # Update Chart
        self.figure.clear()
        if not stats["Algo"]:
            self.canvas_plot.draw()
            return
            
        ax = self.figure.add_subplot(111)
        self.figure.patch.set_facecolor(self.colors["card"])
        ax.set_facecolor(self.colors["card"])
        
        x = np.arange(len(stats["Algo"]))
        width = 0.25
        
        # Draw bars
        ax.bar(x - width, stats["AvgWT"], width, label='Avg WT', color=self.colors["green"])
        ax.bar(x, stats["AvgTAT"], width, label='Avg TAT', color=self.colors["blue"])
        ax.bar(x + width, stats["AvgRT"], width, label='Avg RT', color=self.colors["purple"])
        
        # Styling axes
        ax.set_ylabel('Time (ms)', color=self.colors["text"], fontname="Segoe UI", fontsize=9)
        ax.set_title('Average Performance Comparison', color=self.colors["accent"], fontname="Segoe UI", fontsize=11, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels(stats["Algo"], rotation=12, ha="right", color=self.colors["text"], fontname="Segoe UI", fontsize=8)
        
        ax.tick_params(colors=self.colors["text_sub"], labelsize=8)
        for spine in ('bottom', 'top', 'left', 'right'):
            ax.spines[spine].set_color(self.colors["border"])
            
        ax.grid(True, color=self.colors["border"], linestyle=":", linewidth=0.8)
        
        legend = ax.legend(facecolor=self.colors["card"], edgecolor=self.colors["border"])
        for text in legend.get_texts():
            text.set_color(self.colors["text"])
            text.set_fontname("Segoe UI")
            text.set_fontsize(8)
            
        self.figure.tight_layout()
        self.canvas_plot.draw()
