import copy
from cpu_scheduler.models import SystemState
from cpu_scheduler.algorithms.utils import merge_gantt

def schedule_priority_non_preemptive(processes_input, high_to_low=False):
    """
    Priority scheduling (Non-Preemptive).
    high_to_low=True means larger integer is higher priority.
    high_to_low=False means smaller integer (0, 1) is higher priority.
    """
    processes = [copy.copy(p) for p in processes_input]
    if not processes:
        return [], [], []
        
    job_queue = processes[:]
    ready_queue = []
    completed = []
    
    current_time = 0
    gantt_slices = []
    state_history = []
    current_process = None
    
    while len(completed) < len(processes):
        arrived = [p for p in job_queue if p.arrival_time <= current_time]
        for p in arrived:
            ready_queue.append(p)
            job_queue.remove(p)
            
        if current_process is None:
            if ready_queue:
                # Sort: Priority first, then arrival time, then PID
                ready_queue.sort(key=lambda p: (
                    -p.priority if high_to_low else p.priority,
                    p.arrival_time,
                    p.pid
                ))
                current_process = ready_queue.pop(0)
                if current_process.first_start_time == -1:
                    current_process.first_start_time = current_time
                    
        running_pid = current_process.pid if current_process else "IDLE"
        rq_pids = [p.pid for p in ready_queue]
        jq_pids = [p.pid for p in job_queue]
        gantt_hist = merge_gantt(gantt_slices)
        state_history.append(SystemState(current_time, running_pid, rq_pids, jq_pids, gantt_hist))
        
        if current_process:
            gantt_slices.append((current_process.pid, current_time, current_time + 1))
            current_process.remaining_time -= 1
            if current_process.remaining_time == 0:
                current_process.completion_time = current_time + 1
                current_process.calculate_metrics()
                completed.append(current_process)
                current_process = None
        else:
            gantt_slices.append(("IDLE", current_time, current_time + 1))
            
        current_time += 1
        
    gantt_hist = merge_gantt(gantt_slices)
    state_history.append(SystemState(current_time, "IDLE", [], [], gantt_hist))
    return completed, gantt_hist, state_history

def schedule_priority_preemptive(processes_input, high_to_low=False):
    processes = [copy.copy(p) for p in processes_input]
    if not processes:
        return [], [], []
        
    job_queue = processes[:]
    ready_queue = []
    completed = []
    
    current_time = 0
    gantt_slices = []
    state_history = []
    current_process = None
    
    while len(completed) < len(processes):
        arrived = [p for p in job_queue if p.arrival_time <= current_time]
        for p in arrived:
            ready_queue.append(p)
            job_queue.remove(p)
            
        if current_process:
            ready_queue.append(current_process)
            current_process = None
            
        if ready_queue:
            ready_queue.sort(key=lambda p: (
                -p.priority if high_to_low else p.priority,
                p.arrival_time,
                p.pid
            ))
            current_process = ready_queue.pop(0)
            if current_process.first_start_time == -1:
                current_process.first_start_time = current_time
                
        running_pid = current_process.pid if current_process else "IDLE"
        rq_pids = [p.pid for p in ready_queue]
        jq_pids = [p.pid for p in job_queue]
        gantt_hist = merge_gantt(gantt_slices)
        state_history.append(SystemState(current_time, running_pid, rq_pids, jq_pids, gantt_hist))
        
        if current_process:
            gantt_slices.append((current_process.pid, current_time, current_time + 1))
            current_process.remaining_time -= 1
            if current_process.remaining_time == 0:
                current_process.completion_time = current_time + 1
                current_process.calculate_metrics()
                completed.append(current_process)
                current_process = None
        else:
            gantt_slices.append(("IDLE", current_time, current_time + 1))
            
        current_time += 1
        
    gantt_hist = merge_gantt(gantt_slices)
    state_history.append(SystemState(current_time, "IDLE", [], [], gantt_hist))
    return completed, gantt_hist, state_history
