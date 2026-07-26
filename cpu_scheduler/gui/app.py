import tkinter as tk
from tkinter import ttk, messagebox
import random

# Import visual elements
from cpu_scheduler.gui.theme import THEME_COLORS, COLOR_PALETTE, setup_ttk_styles
from cpu_scheduler.gui.widgets import ToolTip, MetricCard, ProcessInputForm
from cpu_scheduler.gui.gantt import GanttChartCanvas
from cpu_scheduler.gui.simulator import SimulationPanel
from cpu_scheduler.gui.comparison import ComparisonWidget

# Import models & core algorithms
from cpu_scheduler.models import Process
from cpu_scheduler.algorithms import (
    schedule_fcfs,
    schedule_sjf_non_preemptive,
    schedule_sjf_preemptive,
    schedule_priority_non_preemptive,
    schedule_priority_preemptive,
    schedule_round_robin
)

class SchedulerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CPU Scheduling Simulator")
        self.geometry("1300x820")
        self.minsize(1100, 700)
        
        self.colors = THEME_COLORS
        self.configure(bg=self.colors["bg"])
        
        # Core data store
        self.processes = []
        self.process_colors = {}
        
        # Setup styling
        setup_ttk_styles(self.colors)
        
        # Setup shared tooltip instance
        self.tooltip = ToolTip(self)
        
        self.create_layout()
        
        # Initial Demo Loading
        self.load_demo_dataset()

    def create_layout(self):
        # 1. Main Header
        header = tk.Frame(self, bg=self.colors["bg"], height=65)
        header.pack(side="top", fill="x", padx=20, pady=(10, 5))
        
        ttk.Label(header, text="CPU SCHEDULING SIMULATOR", style="Heading.TLabel").pack(side="left")
        ttk.Label(header, text="Modular Architecture & Side-by-Side Unified Dashboard", style="Subheading.TLabel").pack(side="left", padx=15, pady=6)
        
        # 2. Workspace splitter (Sidebar & Dashboard Panel)
        main_split = tk.Frame(self, bg=self.colors["bg"])
        main_split.pack(side="top", fill="both", expand=True, padx=20, pady=5)
        
        # Left Panel (Sidebar - Input & Controls)
        sidebar = tk.Frame(main_split, bg=self.colors["card"], width=355, bd=1, relief="solid", highlightbackground=self.colors["border"])
        sidebar.pack(side="left", fill="y", padx=(0, 10))
        sidebar.pack_propagate(False)
        self.build_sidebar(sidebar)
        
        # Right Panel (Dashboard split side-by-side)
        dashboard = tk.Frame(main_split, bg=self.colors["bg"])
        dashboard.pack(side="right", fill="both", expand=True)
        self.build_dashboard(dashboard)

    def build_sidebar(self, parent):
        content = tk.Frame(parent, bg=self.colors["card"], padx=15, pady=15)
        content.pack(fill="both", expand=True)
        
        # Form
        self.input_form = ProcessInputForm(content, self.add_process, self.colors)
        self.input_form.pack(fill="x", pady=(0, 5))
        
        ttk.Separator(content, orient="horizontal").pack(fill="x", pady=6)
        
        # Process list display title
        ttk.Label(content, text="CURRENT PROCESSES", style="CardHeading.TLabel").pack(anchor="w", pady=(0, 3))
        
        # Table of current processes (fixed height to prevent pushing settings off-screen)
        tree_frame = tk.Frame(content, bg=self.colors["card"])
        tree_frame.pack(fill="x", expand=False, pady=3)
        
        self.proc_tree = ttk.Treeview(tree_frame, columns=("PID", "AT", "BT", "Prio"), show="headings", height=4)
        self.proc_tree.heading("PID", text="PID")
        self.proc_tree.heading("AT", text="AT")
        self.proc_tree.heading("BT", text="BT")
        self.proc_tree.heading("Prio", text="Prio")
        
        for col in ("PID", "AT", "BT", "Prio"):
            self.proc_tree.column(col, anchor="center", width=55)
            
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.proc_tree.yview)
        self.proc_tree.configure(yscrollcommand=tree_scroll.set)
        
        self.proc_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")
        
        # Action Buttons (Merged into a single compact grid to save vertical space)
        btn_grid = tk.Frame(content, bg=self.colors["card"])
        btn_grid.pack(fill="x", pady=3)
        
        btn_cfg = {"font": ("Segoe UI", 9), "bd": 0, "relief": "flat", "cursor": "hand2", "pady": 2}
        
        tk.Button(btn_grid, text="Delete Selected", bg="#393e46", fg=self.colors["text"], command=self.delete_selected, **btn_cfg).grid(row=0, column=0, sticky="ew", padx=(0, 2), pady=2)
        tk.Button(btn_grid, text="Clear All", bg="#393e46", fg=self.colors["text"], command=self.clear_all, **btn_cfg).grid(row=0, column=1, sticky="ew", padx=(2, 0), pady=2)
        tk.Button(btn_grid, text="Load Demo Case", bg="#393e46", fg=self.colors["text"], command=self.load_demo_dataset, **btn_cfg).grid(row=1, column=0, sticky="ew", padx=(0, 2), pady=2)
        tk.Button(btn_grid, text="Random List", bg="#393e46", fg=self.colors["text"], command=self.add_random_list, **btn_cfg).grid(row=1, column=1, sticky="ew", padx=(2, 0), pady=2)
        
        btn_grid.columnconfigure(0, weight=1)
        btn_grid.columnconfigure(1, weight=1)
        
        ttk.Separator(content, orient="horizontal").pack(fill="x", pady=6)
        
        # Settings
        ttk.Label(content, text="ALGORITHM SETTINGS", style="CardHeading.TLabel").pack(anchor="w", pady=(0, 8))
        
        cfg_frame = tk.Frame(content, bg=self.colors["card"])
        cfg_frame.pack(fill="x", pady=5)
        
        # Algo selection
        tk.Label(cfg_frame, text="Algorithm:", bg=self.colors["card"], fg=self.colors["text_sub"], font=("Segoe UI", 9)).grid(row=0, column=0, sticky="w", pady=4)
        self.algo_var = tk.StringVar(value="FCFS")
        self.algo_dropdown = ttk.Combobox(
            cfg_frame, textvariable=self.algo_var, state="readonly",
            values=[
                "FCFS",
                "SJF (Non-Preemptive)",
                "SJF (Preemptive - SRTF)",
                "Priority (Non-Preemptive)",
                "Priority (Preemptive)",
                "Round Robin",
                "Compare All"
            ]
        )
        self.algo_dropdown.grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=4)
        self.algo_dropdown.bind("<<ComboboxSelected>>", self.on_algo_change)
        
        # RR quantum
        self.quantum_lbl = tk.Label(cfg_frame, text="Quantum (Q):", bg=self.colors["card"], fg=self.colors["text_sub"], font=("Segoe UI", 9))
        self.quantum_lbl.grid(row=1, column=0, sticky="w", pady=4)
        self.quantum_var = tk.IntVar(value=2)
        self.quantum_spin = tk.Spinbox(cfg_frame, from_=1, to=50, textvariable=self.quantum_var, bg=self.colors["bg"], fg=self.colors["text"], bd=0, width=5)
        self.quantum_spin.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=4)
        
        # Priority rule
        self.prio_lbl = tk.Label(cfg_frame, text="Priority rule:", bg=self.colors["card"], fg=self.colors["text_sub"], font=("Segoe UI", 9))
        self.prio_lbl.grid(row=2, column=0, sticky="w", pady=4)
        self.prio_rule_var = tk.BooleanVar(value=False)
        self.prio_check = tk.Checkbutton(
            cfg_frame, text="High number is high Priority", variable=self.prio_rule_var,
            bg=self.colors["card"], fg=self.colors["text"], activebackground=self.colors["card"],
            activeforeground=self.colors["text"], selectcolor=self.colors["card"], font=("Segoe UI", 9)
        )
        self.prio_check.grid(row=2, column=1, sticky="w", padx=(10, 0), pady=4)
        cfg_frame.columnconfigure(1, weight=1)
        
        self.sync_widgets()
        
        # RUN BUTTON
        tk.Button(
            content, text="⚡ Run Simulator", bg=self.colors["accent"], fg=self.colors["bg"],
            activebackground="#00e8f2", activeforeground=self.colors["bg"],
            font=("Segoe UI", 10, "bold"), bd=0, relief="flat", cursor="hand2",
            padx=10, pady=7, command=self.run_simulation
        ).pack(fill="x", pady=(10, 0))

    def build_dashboard(self, parent):
        # Configure layout to be a side-by-side two-column dashboard
        parent.columnconfigure(0, weight=1)
        parent.columnconfigure(1, weight=1)
        parent.rowconfigure(0, weight=1)
        
        # 1. Left Column: Simulation Visualizer & Results
        left_col = tk.Frame(parent, bg=self.colors["bg"])
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.build_simulation_column(left_col)
        
        # 2. Right Column: Comparison Table & Charts
        right_col = tk.Frame(parent, bg=self.colors["bg"])
        right_col.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        
        self.comparison_widget = ComparisonWidget(right_col, self.colors)
        self.comparison_widget.pack(fill="both", expand=True)

    def build_simulation_column(self, parent):
        # Configure vertical grid inside left column
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(0, weight=0)  # Metric cards
        parent.rowconfigure(1, weight=0)  # Gantt / Visual player
        parent.rowconfigure(2, weight=1)  # Results table (stretches to take remaining height)
        
        # 1. Metric Cards Row
        cards_frame = tk.Frame(parent, bg=self.colors["bg"])
        cards_frame.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        
        self.wt_card = MetricCard(cards_frame, "Average Waiting", self.colors["green"], self.colors)
        self.wt_card.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        self.tat_card = MetricCard(cards_frame, "Average Turnaround", self.colors["blue"], self.colors)
        self.tat_card.pack(side="left", fill="both", expand=True, padx=2)
        
        self.rt_card = MetricCard(cards_frame, "Average Response", self.colors["purple"], self.colors)
        self.rt_card.pack(side="left", fill="both", expand=True, padx=(5, 0))
        
        # 2. Timeline Gantt & Playback Panel
        gantt_wrapper = tk.Frame(parent, bg=self.colors["card"], bd=1, relief="solid", highlightbackground=self.colors["border"])
        gantt_wrapper.grid(row=1, column=0, sticky="ew", pady=5)
        
        title_bar = tk.Frame(gantt_wrapper, bg="#1e1e24", padx=12, pady=6)
        title_bar.pack(fill="x")
        ttk.Label(title_bar, text="Interactive Gantt Timeline & State Player", style="CardHeading.TLabel").pack(side="left")
        
        canvas_parent = tk.Frame(gantt_wrapper, bg=self.colors["card"])
        canvas_parent.pack(fill="x", padx=12, pady=(0, 5))
        
        self.gantt_canvas = GanttChartCanvas(canvas_parent, self.colors, self.tooltip)
        self.gantt_canvas.pack(fill="x")
        
        # Playback panel
        self.sim_panel = SimulationPanel(gantt_wrapper, self.colors, self.gantt_canvas)
        self.sim_panel.pack(fill="x", padx=12, pady=(0, 8))
        
        # 3. Simulation Results Table (stretches dynamically)
        table_wrapper = tk.Frame(parent, bg=self.colors["card"], bd=1, relief="solid", highlightbackground=self.colors["border"])
        table_wrapper.grid(row=2, column=0, sticky="nsew", pady=(5, 0))
        
        tbl_bar = tk.Frame(table_wrapper, bg="#1e1e24", padx=12, pady=6)
        tbl_bar.pack(fill="x")
        self.run_algo_lbl = tk.Label(tbl_bar, text="Simulation Results Table", bg="#1e1e24", fg=self.colors["text"], font=("Segoe UI", 10, "bold"))
        self.run_algo_lbl.pack(side="left")
        
        table_parent = tk.Frame(table_wrapper, bg=self.colors["card"])
        table_parent.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        
        # Compact headers & narrow columns to fit the 2-column sidebar split
        self.results_tree = ttk.Treeview(table_parent, columns=("PID", "AT", "BT", "Prio", "CT", "TAT", "WT", "RT"), show="headings", height=5)
        self.results_tree.heading("PID", text="PID")
        self.results_tree.heading("AT", text="Arrival")
        self.results_tree.heading("BT", text="Burst")
        self.results_tree.heading("Prio", text="Prio")
        self.results_tree.heading("CT", text="CT")
        self.results_tree.heading("TAT", text="TAT")
        self.results_tree.heading("WT", text="WT")
        self.results_tree.heading("RT", text="RT")
        
        for col in ("PID", "AT", "BT", "Prio", "CT", "TAT", "WT", "RT"):
            self.results_tree.column(col, anchor="center", minwidth=40, width=54)
            
        tree_scroll = ttk.Scrollbar(table_parent, orient="vertical", command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=tree_scroll.set)
        
        self.results_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")

    def on_algo_change(self, event=None):
        self.sync_widgets()

    def sync_widgets(self):
        algo = self.algo_var.get()
        if algo == "Round Robin":
            self.quantum_lbl.grid()
            self.quantum_spin.grid()
        else:
            self.quantum_lbl.grid_remove()
            self.quantum_spin.grid_remove()
            
        if "Priority" in algo:
            self.prio_lbl.grid()
            self.prio_check.grid()
        else:
            self.prio_lbl.grid_remove()
            self.prio_check.grid_remove()

    def add_process(self, pid, at_str, bt_str, prio_str):
        if not pid:
            messagebox.showwarning("Validation Error", "Process ID cannot be empty.")
            return
            
        if any(p.pid == pid for p in self.processes):
            messagebox.showwarning("Validation Error", f"Process ID '{pid}' already exists.")
            return
            
        try:
            arrival_time = int(at_str)
            burst_time = int(bt_str)
            priority = int(prio_str) if prio_str else 0
            
            if arrival_time < 0 or burst_time <= 0 or priority < 0:
                raise ValueError("Values must be non-negative, and Burst must be > 0.")
        except ValueError as e:
            messagebox.showwarning("Validation Error", f"Invalid values: {e}\nValues must be integers. Burst must be > 0.")
            return
            
        # Register color
        if pid not in self.process_colors:
            used = self.process_colors.values()
            avail = [c for c in COLOR_PALETTE if c not in used]
            if not avail:
                avail = COLOR_PALETTE
            self.process_colors[pid] = random.choice(avail)
            
        self.processes.append(Process(pid, arrival_time, burst_time, priority))
        self.refresh_process_tree()
        self.suggest_next_pid()

    def suggest_next_pid(self):
        next_num = 1
        pids = [int(p.pid[1:]) for p in self.processes if p.pid.startswith("P") and p.pid[1:].isdigit()]
        if pids:
            next_num = max(pids) + 1
        self.input_form.set_pid_suggestion(f"P{next_num}")

    def refresh_process_tree(self):
        for item in self.proc_tree.get_children():
            self.proc_tree.delete(item)
            
        sorted_p = sorted(self.processes, key=lambda p: (p.arrival_time, p.pid))
        for p in sorted_p:
            self.proc_tree.insert("", tk.END, values=(p.pid, p.arrival_time, p.burst_time, p.priority))

    def delete_selected(self):
        sel = self.proc_tree.selection()
        if not sel:
            messagebox.showinfo("Action Required", "Select a process in the table below to delete.")
            return
            
        vals = self.proc_tree.item(sel[0])["values"]
        pid = str(vals[0])
        self.processes = [p for p in self.processes if p.pid != pid]
        self.refresh_process_tree()
        self.suggest_next_pid()

    def clear_all(self):
        self.processes = []
        self.process_colors = {}
        self.refresh_process_tree()
        self.suggest_next_pid()

    def load_demo_dataset(self):
        self.clear_all()
        samples = [
            ("P1", 0, 8, 3),
            ("P2", 1, 4, 1),
            ("P3", 2, 9, 4),
            ("P4", 3, 5, 2),
        ]
        for pid, at, bt, prio in samples:
            self.process_colors[pid] = COLOR_PALETTE[(int(pid[1:]) - 1) % len(COLOR_PALETTE)]
            self.processes.append(Process(pid, at, bt, prio))
            
        self.refresh_process_tree()
        self.suggest_next_pid()

    def add_random_list(self):
        self.clear_all()
        count = random.randint(4, 6)
        for i in range(1, count + 1):
            pid = f"P{i}"
            at = random.randint(0, 8)
            bt = random.randint(2, 10)
            prio = random.randint(1, 5)
            self.process_colors[pid] = COLOR_PALETTE[(i - 1) % len(COLOR_PALETTE)]
            self.processes.append(Process(pid, at, bt, prio))
            
        self.refresh_process_tree()
        self.suggest_next_pid()

    def execute_algo(self, name, proc_list):
        prio_rule = self.prio_rule_var.get()
        quantum = self.quantum_var.get()
        
        # Reset process execution states
        for p in proc_list:
            p.reset()
            
        if name == "FCFS":
            return schedule_fcfs(proc_list)
        elif name == "SJF (Non-Preemptive)":
            return schedule_sjf_non_preemptive(proc_list)
        elif name == "SJF (Preemptive - SRTF)":
            return schedule_sjf_preemptive(proc_list)
        elif name == "Priority (Non-Preemptive)":
            return schedule_priority_non_preemptive(proc_list, high_to_low=prio_rule)
        elif name == "Priority (Preemptive)":
            return schedule_priority_preemptive(proc_list, high_to_low=prio_rule)
        elif name == "Round Robin":
            return schedule_round_robin(proc_list, time_quantum=quantum)
            
        return [], [], []

    def run_simulation(self):
        if not self.processes:
            messagebox.showwarning("Simulation Warning", "Please add at least one process first.")
            return
            
        algo = self.algo_var.get()
        
        if algo == "Compare All":
            self.run_comparison()
            return
            
        # Run single algorithm scheduling
        res_p, gantt, states = self.execute_algo(algo, self.processes)
        
        # 1. Update Left Column Metric Cards
        n = len(res_p)
        avg_wt = sum(p.waiting_time for p in res_p) / n
        avg_tat = sum(p.turnaround_time for p in res_p) / n
        avg_rt = sum(p.response_time for p in res_p) / n
        
        self.wt_card.update_value(avg_wt)
        self.tat_card.update_value(avg_tat)
        self.rt_card.update_value(avg_rt)
        
        # 2. Re-populate Left Column Results table
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
            
        res_p.sort(key=lambda p: p.pid)
        for p in res_p:
            self.results_tree.insert("", tk.END, values=(
                p.pid, p.arrival_time, p.burst_time, p.priority,
                p.completion_time, p.turnaround_time, p.waiting_time, p.response_time
            ))
            
        self.run_algo_lbl.config(text=f"Results Table: {algo}")
        
        # 3. Load Simulation states to left column player panel
        self.sim_panel.load_simulation(states, self.process_colors)
        
        # 4. Automatically refresh the Comparison on the right column!
        self.run_comparison()

    def run_comparison(self):
        algos = [
            "FCFS",
            "SJF (Non-Preemptive)",
            "SJF (Preemptive - SRTF)",
            "Priority (Non-Preemptive)",
            "Priority (Preemptive)",
            "Round Robin"
        ]
        
        tbl_data = []
        stats = {"Algo": [], "AvgWT": [], "AvgTAT": [], "AvgRT": []}
        
        for name in algos:
            res_p, _, _ = self.execute_algo(name, self.processes)
            if not res_p:
                continue
                
            n = len(res_p)
            avg_wt = sum(p.waiting_time for p in res_p) / n
            avg_tat = sum(p.turnaround_time for p in res_p) / n
            avg_rt = sum(p.response_time for p in res_p) / n
            
            label_map = {
                "FCFS": "FCFS",
                "SJF (Non-Preemptive)": "SJF NP",
                "SJF (Preemptive - SRTF)": "SJF Pre",
                "Priority (Non-Preemptive)": "Prio NP",
                "Priority (Preemptive)": "Prio Pre",
                "Round Robin": f"RR (Q={self.quantum_var.get()})"
            }
            
            tbl_data.append((name, f"{avg_wt:.2f} ms", f"{avg_tat:.2f} ms", f"{avg_rt:.2f} ms"))
            
            stats["Algo"].append(label_map[name])
            stats["AvgWT"].append(avg_wt)
            stats["AvgTAT"].append(avg_tat)
            stats["AvgRT"].append(avg_rt)
            
        self.comparison_widget.load_comparison_data(tbl_data, stats, self.quantum_var.get())
