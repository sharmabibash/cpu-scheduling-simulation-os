import tkinter as tk
from tkinter import ttk

class SimulationPanel(tk.Frame):
    """Visualizes the step-by-step simulation state (queues, CPU) and playback controls."""
    def __init__(self, parent, colors_dict, gantt_canvas_ref):
        super().__init__(parent, bg=colors_dict["bg"])
        self.colors = colors_dict
        self.gantt_canvas = gantt_canvas_ref
        
        # State variables
        self.states = []            # List of SystemState snapshots
        self.current_idx = 0        # Current index in state history
        self.is_playing = False     # Playback state
        self.play_job_id = None     # Tkinter after handle
        self.process_colors = {}    # Process ID color map
        self.tick_delay = 500       # Playback speed (ms)
        
        self.create_widgets()

    def create_widgets(self):
        # 1. State Visualizer Frame (Job Queue, Ready Queue, CPU)
        state_visualizer = tk.Frame(self, bg=self.colors["bg"])
        state_visualizer.pack(fill="x", pady=10)
        
        # Job Queue Container Card (Fixed height to prevent pushing other elements)
        self.jq_card = tk.Frame(state_visualizer, bg=self.colors["card"], bd=1, relief="solid", highlightbackground=self.colors["border"], height=75)
        self.jq_card.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self.jq_card.pack_propagate(False)
        tk.Label(self.jq_card, text="JOB QUEUE (Unarrived)", bg=self.colors["card"], fg=self.colors["text_sub"], font=("Segoe UI", 8, "bold")).pack(pady=(4, 2))
        self.jq_list_frame = tk.Frame(self.jq_card, bg=self.colors["card"])
        self.jq_list_frame.pack(fill="both", expand=True, padx=10, pady=(0, 4))
        
        # Ready Queue Container Card
        self.rq_card = tk.Frame(state_visualizer, bg=self.colors["card"], bd=1, relief="solid", highlightbackground=self.colors["border"], height=75)
        self.rq_card.pack(side="left", fill="both", expand=True, padx=5)
        self.rq_card.pack_propagate(False)
        tk.Label(self.rq_card, text="READY QUEUE (FIFO)", bg=self.colors["card"], fg=self.colors["text_sub"], font=("Segoe UI", 8, "bold")).pack(pady=(4, 2))
        self.rq_list_frame = tk.Frame(self.rq_card, bg=self.colors["card"])
        self.rq_list_frame.pack(fill="both", expand=True, padx=10, pady=(0, 4))
        
        # CPU Socket Card
        self.cpu_card = tk.Frame(state_visualizer, bg=self.colors["card"], bd=1, relief="solid", highlightbackground=self.colors["border"], width=130, height=75)
        self.cpu_card.pack(side="left", fill="both", padx=(10, 0))
        self.cpu_card.pack_propagate(False)
        tk.Label(self.cpu_card, text="ACTIVE CPU", bg=self.colors["card"], fg=self.colors["accent"], font=("Segoe UI", 8, "bold")).pack(pady=(4, 2))
        self.cpu_core = tk.Frame(self.cpu_card, bg=self.colors["bg"], bd=1, relief="solid", highlightbackground=self.colors["border"])
        self.cpu_core.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        self.cpu_proc_lbl = tk.Label(self.cpu_core, text="IDLE", bg=self.colors["bg"], fg=self.colors["text_sub"], font=("Segoe UI", 12, "bold"))
        self.cpu_proc_lbl.pack(expand=True)
        
        # 2. Prominent Clock Display
        clock_frame = tk.Frame(self, bg=self.colors["bg"])
        clock_frame.pack(fill="x", pady=5)
        self.clock_lbl = tk.Label(clock_frame, text="CLOCK: 00 ms", bg=self.colors["bg"], fg=self.colors["text"], font=("Consolas", 18, "bold"))
        self.clock_lbl.pack(anchor="center")
        
        # 3. Playback Control Panel
        controls_frame = tk.Frame(self, bg=self.colors["card"], bd=1, relief="solid", highlightbackground=self.colors["border"], padx=15, pady=8)
        controls_frame.pack(fill="x", pady=(5, 0))
        
        # Button groups (Reset, Step Back, Play/Pause, Step Forward)
        btn_container = tk.Frame(controls_frame, bg=self.colors["card"])
        btn_container.pack(side="left")
        
        btn_cfg = {"font": ("Segoe UI", 9, "bold"), "bd": 0, "relief": "flat", "cursor": "hand2", "padx": 10, "pady": 4}
        
        self.btn_reset = tk.Button(btn_container, text="⏹ Stop/Reset", bg="#393e46", fg=self.colors["text"], command=self.reset_sim, **btn_cfg)
        self.btn_reset.grid(row=0, column=0, padx=3)
        
        self.btn_back = tk.Button(btn_container, text="⏮ Step Back", bg="#393e46", fg=self.colors["text"], command=self.step_backward, **btn_cfg)
        self.btn_back.grid(row=0, column=1, padx=3)
        
        self.btn_play = tk.Button(btn_container, text="▶ Play", bg=self.colors["accent"], fg=self.colors["bg"], command=self.toggle_play, **btn_cfg)
        self.btn_play.grid(row=0, column=2, padx=3)
        
        self.btn_next = tk.Button(btn_container, text="Step Next ⏭", bg="#393e46", fg=self.colors["text"], command=self.step_forward, **btn_cfg)
        self.btn_next.grid(row=0, column=3, padx=3)
        
        # Speed slider on the right
        speed_container = tk.Frame(controls_frame, bg=self.colors["card"])
        speed_container.pack(side="right", padx=10)
        
        tk.Label(speed_container, text="Speed (s/tick):", bg=self.colors["card"], fg=self.colors["text_sub"], font=("Segoe UI", 9)).pack(side="left", padx=5)
        self.speed_slider = tk.Scale(
            speed_container, from_=0.1, to=2.0, resolution=0.1, orient="horizontal",
            bg=self.colors["card"], fg=self.colors["text"], highlightthickness=0,
            activebackground=self.colors["accent"], length=150, command=self.update_speed
        )
        self.speed_slider.set(0.5)
        self.speed_slider.pack(side="left")

    def update_speed(self, val):
        self.tick_delay = int(float(val) * 1000)

    def load_simulation(self, states, process_colors):
        self.reset_sim()
        self.states = states
        self.process_colors = process_colors
        self.current_idx = 0
        self.render_current_state()

    def render_current_state(self):
        if not self.states:
            return
            
        state = self.states[self.current_idx]
        
        # Update Clock
        self.clock_lbl.config(text=f"CLOCK: {state.time:02d} ms")
        
        # Update CPU Core socket
        if state.running_pid == "IDLE":
            self.cpu_core.config(bg=self.colors["bg"])
            self.cpu_proc_lbl.config(text="IDLE", fg=self.colors["text_sub"], bg=self.colors["bg"])
        else:
            p_color = self.process_colors.get(state.running_pid, self.colors["accent"])
            self.cpu_core.config(bg=p_color)
            self.cpu_proc_lbl.config(text=state.running_pid, fg="#121214", bg=p_color)
            
        # Refresh Job Queue lists
        for child in self.jq_list_frame.winfo_children():
            child.destroy()
            
        if not state.job_queue:
            tk.Label(self.jq_list_frame, text="Empty", bg=self.colors["card"], fg=self.colors["idle"], font=("Segoe UI", 9, "italic")).pack(pady=10)
        else:
            for pid in state.job_queue:
                p_color = self.process_colors.get(pid, "#888888")
                lbl = tk.Label(
                    self.jq_list_frame, text=pid, bg=p_color, fg="#121214",
                    font=("Segoe UI", 9, "bold"), padx=10, pady=4, bd=0
                )
                lbl.pack(side="left", padx=3, pady=5)
                
        # Refresh Ready Queue lists
        for child in self.rq_list_frame.winfo_children():
            child.destroy()
            
        if not state.ready_queue:
            tk.Label(self.rq_list_frame, text="Empty (CPU Idle / Complete)", bg=self.colors["card"], fg=self.colors["idle"], font=("Segoe UI", 9, "italic")).pack(pady=10)
        else:
            for pid in state.ready_queue:
                p_color = self.process_colors.get(pid, "#888888")
                lbl = tk.Label(
                    self.rq_list_frame, text=pid, bg=p_color, fg="#121214",
                    font=("Segoe UI", 9, "bold"), padx=10, pady=4, bd=0
                )
                lbl.pack(side="left", padx=3, pady=5)
                
        # Synchronize and draw current Gantt Chart State
        self.gantt_canvas.draw_gantt(state.gantt_history, self.process_colors)

    def toggle_play(self):
        if not self.states:
            return
            
        if self.is_playing:
            self.pause_sim()
        else:
            self.play_sim()

    def play_sim(self):
        self.is_playing = True
        self.btn_play.config(text="⏸ Pause", bg="#e84545", fg=self.colors["text"])
        self.run_playback_loop()

    def pause_sim(self):
        self.is_playing = False
        self.btn_play.config(text="▶ Play", bg=self.colors["accent"], fg=self.colors["bg"])
        if self.play_job_id:
            self.after_cancel(self.play_job_id)
            self.play_job_id = None

    def reset_sim(self):
        self.pause_sim()
        self.current_idx = 0
        self.render_current_state()

    def step_forward(self):
        self.pause_sim()
        if self.states and self.current_idx < len(self.states) - 1:
            self.current_idx += 1
            self.render_current_state()

    def step_backward(self):
        self.pause_sim()
        if self.states and self.current_idx > 0:
            self.current_idx -= 1
            self.render_current_state()

    def run_playback_loop(self):
        if not self.is_playing:
            return
            
        if self.current_idx < len(self.states) - 1:
            self.current_idx += 1
            self.render_current_state()
            self.play_job_id = self.after(self.tick_delay, self.run_playback_loop)
        else:
            # Reached end
            self.pause_sim()
