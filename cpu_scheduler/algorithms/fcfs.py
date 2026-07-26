import copy
from cpu_scheduler.models import SystemState
from cpu_scheduler.algorithms.utils import merge_gantt

def schedule_fcfs(processes_input):
    processes = [copy.copy(p) for p in processes_input]
    if not processes:
        return [], [], []
    
    # Sort initially by arrival time and PID
    processes.sort(key=lambda p: (p.arrival_time, p.pid))
    
    job_queue = processes[:]
    ready_queue = []
    completed = []
    
    current_time = 0
    gantt_slices = []
    state_history = []
    current_process = None
    
    while len(completed) < len(processes):
        # Enqueue new arrivals
        arrived = [p for p in job_queue if p.arrival_time <= current_time]
        for p in arrived:
            ready_queue.append(p)
            job_queue.remove(p)
            
        # Schedule process if CPU is idle
        if current_process is None:
            if ready_queue:
                current_process = ready_queue.pop(0)
                if current_process.first_start_time == -1:
                    current_process.first_start_time = current_time
        
        # Save snapshot BEFORE cycle execution
        running_pid = current_process.pid if current_process else "IDLE"
        rq_pids = [p.pid for p in ready_queue]
        jq_pids = [p.pid for p in job_queue]
        gantt_hist = merge_gantt(gantt_slices)
        state_history.append(SystemState(current_time, running_pid, rq_pids, jq_pids, gantt_hist))
        
        # Execute 1 unit of time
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
