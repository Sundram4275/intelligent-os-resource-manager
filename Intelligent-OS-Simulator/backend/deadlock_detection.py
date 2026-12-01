def banker_safety(available, allocation, maximum):
    """Banker's safety check. Matrices are processes x resource types."""
    available = [int(x) for x in available]
    allocation = [[int(x) for x in row] for row in allocation]
    maximum = [[int(x) for x in row] for row in maximum]
    if len(allocation) != len(maximum) or not allocation:
        raise ValueError("Allocation and maximum matrices must have the same non-zero number of rows.")
    n, m = len(allocation), len(available)
    if any(len(row) != m for row in allocation + maximum):
        raise ValueError("Every matrix row must match the number of available resource types.")
    if any(x < 0 for x in available) or any(x < 0 for row in allocation + maximum for x in row):
        raise ValueError("Resource values cannot be negative.")
    if any(maximum[i][j] < allocation[i][j] for i in range(n) for j in range(m)):
        raise ValueError("Maximum claim cannot be smaller than current allocation.")
    need = [[maximum[i][j] - allocation[i][j] for j in range(m)] for i in range(n)]
    work = available[:]
    finish = [False] * n
    sequence = []
    changed = True
    while changed:
        changed = False
        for i in range(n):
            if not finish[i] and all(need[i][j] <= work[j] for j in range(m)):
                work = [work[j] + allocation[i][j] for j in range(m)]
                finish[i] = True
                sequence.append(f"P{i+1}")
                changed = True
    safe = all(finish)
    return {"safe": safe, "sequence": sequence if safe else [],
            "need": need,
            "message": "System is in a safe state." if safe else "System is unsafe: no safe sequence was found."}
