class MemoryManager:
    """A simple contiguous first-fit memory allocator for teaching/demo purposes."""
    def __init__(self, total_memory=1024):
        self.total = total_memory
        self.allocations = {}

    def allocate(self, pid, size):
        if not pid or size <= 0:
            return {"success": False, "message": "Enter a process ID and a positive memory size."}
        if pid in self.allocations:
            return {"success": False, "message": "That process already has an allocation."}
        used = sum(self.allocations.values())
        if size > self.total - used:
            return {"success": False, "message": "Not enough free memory."}
        self.allocations[pid] = size
        return {"success": True, "message": f"Allocated {size} MB to {pid}.", **self.snapshot()}

    def free(self, pid):
        if pid not in self.allocations:
            return {"success": False, "message": "No allocation found for that process."}
        size = self.allocations.pop(pid)
        return {"success": True, "message": f"Released {size} MB from {pid}.", **self.snapshot()}

    def snapshot(self):
        used = sum(self.allocations.values())
        return {
            "total": self.total, "used": used, "free": self.total - used,
            "allocations": [{"pid": pid, "size": size} for pid, size in self.allocations.items()]
        }
