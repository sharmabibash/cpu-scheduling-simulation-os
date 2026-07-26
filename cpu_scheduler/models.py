import copy

class Process:
    def __init__(self, pid, arrival_time, burst_time, priority=0):
        self.pid = str(pid)
        self.arrival_time = int(arrival_time)
        self.burst_time = int(burst_time)
        self.priority = int(priority)
        
        # Internal states
        self.remaining_time = self.burst_time
        self.first_start_time = -1
        self.completion_time = 0
        self.turnaround_time = 0
        self.waiting_time = 0
        self.response_time = 0

    def calculate_metrics(self):
        self.turnaround_time = self.completion_time - self.arrival_time
        self.waiting_time = self.turnaround_time - self.burst_time
        self.response_time = self.first_start_time - self.arrival_time

    def reset(self):
        self.remaining_time = self.burst_time
        self.first_start_time = -1
        self.completion_time = 0
        self.turnaround_time = 0
        self.waiting_time = 0
        self.response_time = 0

    def to_dict(self):
        return {
            "pid": self.pid,
            "arrival_time": self.arrival_time,
            "burst_time": self.burst_time,
            "priority": self.priority,
            "completion_time": self.completion_time,
            "turnaround_time": self.turnaround_time,
            "waiting_time": self.waiting_time,
            "response_time": self.response_time
        }

    def __copy__(self):
        p = Process(self.pid, self.arrival_time, self.burst_time, self.priority)
        p.remaining_time = self.remaining_time
        p.first_start_time = self.first_start_time
        p.completion_time = self.completion_time
        p.turnaround_time = self.turnaround_time
        p.waiting_time = self.waiting_time
        p.response_time = self.response_time
        return p


class SystemState:
    """Represents a snapshot of the CPU scheduler state at a specific clock tick."""
    def __init__(self, time, running_pid, ready_queue, job_queue, gantt_history):
        self.time = int(time)
        self.running_pid = str(running_pid) if running_pid else "IDLE"
        self.ready_queue = list(ready_queue)  # List of PIDs (strings)
        self.job_queue = list(job_queue)      # List of PIDs (strings)
        self.gantt_history = copy.deepcopy(gantt_history)  # List of (pid, start, end)
