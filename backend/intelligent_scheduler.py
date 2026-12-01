from .cpu_scheduling import _normalize

def recommend_algorithm(processes):
    jobs = _normalize(processes)
    bursts = [p["burst"] for p in jobs]
    arrivals = [p["arrival"] for p in jobs]
    spread = max(arrivals) - min(arrivals)
    avg_burst = sum(bursts) / len(bursts)
    short_long_ratio = max(bursts) / max(1, min(bursts))
    if len(jobs) == 1:
        choice, reason = "FCFS", "Only one process is present, so a simple FCFS schedule is sufficient."
    elif short_long_ratio >= 3 and spread <= avg_burst:
        choice, reason = "SJF", "Burst times vary considerably and most processes are available early; SJF can reduce average waiting time."
    elif spread > avg_burst:
        choice, reason = "SRTF", "Processes arrive over time; preemptive SRTF can favor newly arrived short jobs."
    else:
        choice, reason = "ROUND_ROBIN", "The workload has several similarly sized processes; Round Robin provides time-sharing fairness."
    return {"recommendation": choice, "reason": reason,
            "note": "This is a transparent rule-based recommendation for simulation, not a real OS scheduler."}
