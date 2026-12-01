import os
from flask import Flask, render_template, request, jsonify
from backend.cpu_scheduling import schedule
from backend.memory_management import MemoryManager
from backend.deadlock_detection import banker_safety
from backend.intelligent_scheduler import recommend_algorithm

app = Flask(__name__)
memory = MemoryManager(total_memory=1024)

@app.route("/")
def index():
    return render_template("index.html")

@app.post("/api/schedule")
def api_schedule():
    data = request.get_json(force=True)
    processes = data.get("processes", [])
    algorithm = data.get("algorithm", "FCFS")
    try:
        result = schedule(processes, algorithm, int(data.get("quantum", 2)))
        return jsonify(result)
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400

@app.post("/api/recommend")
def api_recommend():
    data = request.get_json(force=True)
    try:
        processes = data.get("processes", [])
        return jsonify(recommend_algorithm(processes))
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400

@app.get("/api/memory")
def api_memory():
    return jsonify(memory.snapshot())

@app.post("/api/memory/allocate")
def api_memory_allocate():
    data = request.get_json(force=True)
    try:
        result = memory.allocate(str(data.get("pid", "")).strip(), int(data.get("size", 0)))
        return jsonify(result), (200 if result.get("success") else 400)
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400

@app.post("/api/memory/free")
def api_memory_free():
    data = request.get_json(force=True)
    result = memory.free(str(data.get("pid", "")).strip())
    return jsonify(result), (200 if result.get("success") else 400)

@app.post("/api/deadlock")
def api_deadlock():
    data = request.get_json(force=True)
    try:
        return jsonify(banker_safety(
            data.get("available", []),
            data.get("allocation", []),
            data.get("maximum", [])
        ))
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
