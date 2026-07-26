import tkinter as tk
from tkinter import ttk
import random
from cpu_scheduler.gui.widgets import ToolTip

class GanttChartCanvas(tk.Frame):
    """Scrollable Canvas widget representing execution blocks on a timeline."""
    def __init__(self, parent, colors_dict, tooltip_ref):
        super().__init__(parent, bg=colors_dict["card"])
        self.colors = colors_dict
        self.tooltip = tooltip_ref
        
        # Scrollable Canvas Setup
        self.canvas = tk.Canvas(self, bg=self.colors["bg"], height=95, highlightthickness=0)
        self.scroll = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(xscrollcommand=self.scroll.set)
        
        self.canvas.pack(fill="x", expand=True)
        self.scroll.pack(fill="x", pady=(5, 0))

    def draw_gantt(self, gantt, process_colors):
        self.canvas.delete("all")
        if not gantt:
            return
            
        x_offset = 40
        y_start = 15
        bar_height = 40
        tick_height = 8
        
        total_duration = gantt[-1][2]
        # Dynamically scale width based on timeline length
        pixels_per_unit = max(40, int(800 / max(1, total_duration)))
        
        # Set canvas scrollregion bounds
        canvas_width = total_duration * pixels_per_unit + x_offset + 100
        self.canvas.configure(scrollregion=(0, 0, canvas_width, 95))
        
        # Draw blocks
        for block in gantt:
            pid, start, end = block
            x_start = x_offset + start * pixels_per_unit
            x_end = x_offset + end * pixels_per_unit
            
            # Select colors & text
            if pid == "IDLE":
                bg_color = self.colors["idle"]
                fg_color = self.colors["text_sub"]
                text_label = "IDLE"
                tooltip_text = f"CPU IDLE\nInterval: {start} - {end}\nDuration: {end - start} ms"
            else:
                bg_color = process_colors.get(pid, "#888888")
                fg_color = "#121214"  # High contrast dark text on light process color block
                text_label = pid
                tooltip_text = f"Process: {pid}\nStart: {start} ms\nEnd: {end} ms\nExecution: {end - start} ms"
                
            # Draw block rectangle
            block_id = self.canvas.create_rectangle(
                x_start, y_start, x_end, y_start + bar_height,
                fill=bg_color, outline=self.colors["border"], width=1
            )
            
            # Draw label if it fits
            block_width_px = x_end - x_start
            if block_width_px > 25:
                self.canvas.create_text(
                    x_start + block_width_px/2, y_start + bar_height/2,
                    text=text_label, fill=fg_color, font=("Segoe UI", 9, "bold")
                )
                
            # Bind tooltip hover events
            def make_hover_enter(t_text=tooltip_text):
                return lambda e: self.tooltip.showtip(t_text, e.x_root, e.y_root)
            def make_hover_move(t_text=tooltip_text):
                return lambda e: self.tooltip.showtip(t_text, e.x_root, e.y_root)
            def hover_leave(e):
                self.tooltip.hidetip()
                
            self.canvas.tag_bind(block_id, "<Enter>", make_hover_enter())
            self.canvas.tag_bind(block_id, "<Motion>", make_hover_move())
            self.canvas.tag_bind(block_id, "<Leave>", hover_leave)
            
        # Draw horizontal axis line
        axis_y = y_start + bar_height
        self.canvas.create_line(x_offset, axis_y, x_offset + total_duration * pixels_per_unit, axis_y, fill=self.colors["text_sub"], width=1)
        
        # Sparse ticks if duration is long
        tick_interval = 1
        if total_duration > 35:
            tick_interval = 2
        if total_duration > 70:
            tick_interval = 5
        if total_duration > 150:
            tick_interval = 10
            
        for time_tick in range(0, total_duration + 1, tick_interval):
            x_tick = x_offset + time_tick * pixels_per_unit
            self.canvas.create_line(x_tick, axis_y, x_tick, axis_y + tick_height, fill=self.colors["text_sub"], width=1)
            self.canvas.create_text(
                x_tick, axis_y + tick_height + 10,
                text=str(time_tick), fill=self.colors["text_sub"], font=("Segoe UI", 8)
            )

    def clear(self):
        self.canvas.delete("all")
