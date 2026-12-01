def _normalize(processes):
    if not processes:
        raise ValueError("Add at least one process.")
    normalized = []
    seen = set()
    for item in processes:
        pid = str(item.get("pid", "")).strip()
        if not pid or pid in seen:
            raise ValueError("Each process needs a unique, non-empty Process ID.")
        seen.add(pid)
        arrival = int(item.get("arrival", 0))
        burst = int(item.get("burst", 0))
        priority = int(item.get("priority", 1))
        if arrival < 0 or burst <= 0:
            raise ValueError("Arrival time must be 0 or more and burst time must be positive.")
        normalized.append({"pid": pid, "arrival": arrival, "burst": burst, "priority": priority})
    return normalized

def schedule(processes, algorithm="FCFS", quantum=2):
    jobs = _normalize(processes)
    algorithm = algorithm.upper()
    if algorithm not in {"FCFS", "SJF", "SRTF", "ROUND_ROBIN", "PRIORITY"}:
        raise ValueError("Unsupported scheduling algorithm.")
    if quantum <= 0:
        raise ValueError("Time quantum must be positive.")

    remaining = {p["pid"]: p["burst"] for p in jobs}
    first_start, completion = {}, {}
    timeline = []
    time = 0

    def add_segment(pid, start, end):
        if end <= start:
            return
        if timeline and timeline[-1]["pid"] == pid and timeline[-1]["end"] == start:
            timeline[-1]["end"] = end
        else:
            timeline.append({"pid": pid, "start": start, "end": end})

    if algorithm == "FCFS":
        ordered = sorted(jobs, key=lambda p: (p["arrival"], p["pid"]))
        for p in ordered:
            time = max(time, p["arrival"])
            first_start.setdefault(p["pid"], time)
            end = time + p["burst"]
            add_segment(p["pid"], time, end)
            time = end
            completion[p["pid"]] = time

    elif algorithm == "SJF":
        waiting = jobs[:]
        while waiting:
            ready = [p for p in waiting if p["arrival"] <= time]
            if not ready:
                time = min(p["arrival"] for p in waiting)
                ready = [p for p in waiting if p["arrival"] <= time]
            p = min(ready, key=lambda x: (x["burst"], x["arrival"], x["pid"]))
            waiting.remove(p)
            first_start[p["pid"]] = time
            end = time + p["burst"]
            add_segment(p["pid"], time, end)
            time = end
            completion[p["pid"]] = time

    elif algorithm == "PRIORITY":
        waiting = jobs[:]
        while waiting:
            ready = [p for p in waiting if p["arrival"] <= time]
            if not ready:
                time = min(p["arrival"] for p in waiting)
                ready = [p for p in waiting if p["arrival"] <= time]
            p = min(ready, key=lambda x: (x["priority"], x["arrival"], x["pid"]))
            waiting.remove(p)
            first_start[p["pid"]] = time
            end = time + p["burst"]
            add_segment(p["pid"], time, end)
            time = end
            completion[p["pid"]] = time

    elif algorithm == "SRTF":
        unfinished = {p["pid"]: p for p in jobs}
        while unfinished:
            ready = [p for p in unfinished.values() if p["arrival"] <= time]
            if not ready:
                time = min(p["arrival"] for p in unfinished.values())
                ready = [p for p in unfinished.values() if p["arrival"] <= time]
            p = min(ready, key=lambda x: (remaining[x["pid"]], x["arrival"], x["pid"]))
            pid = p["pid"]
            first_start.setdefault(pid, time)
            next_arrivals = [x["arrival"] for x in unfinished.values() if x["arrival"] > time]
            run_for = min(remaining[pid], (min(next_arrivals) - time) if next_arrivals else remaining[pid])
            end = time + run_for
            add_segment(pid, time, end)
            remaining[pid] -= run_for
            time = end
            if remaining[pid] == 0:
                completion[pid] = time
                del unfinished[pid]

    else:  # Round Robin
        queue, waiting = [], sorted(jobs, key=lambda p: (p["arrival"], p["pid"]))
        i = 0
        while i < len(waiting) or queue:
            if not queue and i < len(waiting) and time < waiting[i]["arrival"]:
                time = waiting[i]["arrival"]
            while i < len(waiting) and waiting[i]["arrival"] <= time:
                queue.append(waiting[i])
                i += 1
            p = queue.pop(0)
            pid = p["pid"]
            first_start.setdefault(pid, time)
            run_for = min(quantum, remaining[pid])
            end = time + run_for
            add_segment(pid, time, end)
            remaining[pid] -= run_for
            time = end
            while i < len(waiting) and waiting[i]["arrival"] <= time:
                queue.append(waiting[i])
                i += 1
            if remaining[pid] > 0:
                queue.append(p)
            else:
                completion[pid] = time

    rows = []
    total_wait = total_turnaround = 0
    for p in jobs:
        pid = p["pid"]
        turnaround = completion[pid] - p["arrival"]
        waiting_time = turnaround - p["burst"]
        response = first_start[pid] - p["arrival"]
        total_wait += waiting_time
        total_turnaround += turnaround
        rows.append({
            "pid": pid, "arrival": p["arrival"], "burst": p["burst"],
            "priority": p["priority"], "completion": completion[pid],
            "turnaround": turnaround, "waiting": waiting_time, "response": response
        })
    makespan = max(completion.values())
    busy = sum(p["burst"] for p in jobs)
    return {
        "algorithm": algorithm, "timeline": timeline, "processes": rows,
        "averages": {
            "waiting": round(total_wait / len(jobs), 2),
            "turnaround": round(total_turnaround / len(jobs), 2),
            "cpu_utilization": round((busy / makespan) * 100, 2) if makespan else 0
        }
    }
