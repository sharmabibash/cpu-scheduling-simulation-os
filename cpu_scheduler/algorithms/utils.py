def merge_gantt(gantt):
    """
    Merges consecutive Gantt chart blocks for the same process.
    e.g., [('P1', 0, 1), ('P1', 1, 2)] -> [('P1', 0, 2)]
    """
    if not gantt:
        return []
    merged = []
    current_pid, current_start, current_end = gantt[0]
    for pid, start, end in gantt[1:]:
        if pid == current_pid and start == current_end:
            current_end = end
        else:
            merged.append((current_pid, current_start, current_end))
            current_pid, current_start, current_end = pid, start, end
    merged.append((current_pid, current_start, current_end))
    return merged
