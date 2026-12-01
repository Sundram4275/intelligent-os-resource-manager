# Intelligent OS Resource Management & Scheduling Simulator

A browser-based educational simulator demonstrating CPU scheduling, memory allocation and Banker's algorithm safety checking. It is a simulation only; it does not control the host operating system.

## Requirements
- Python 3.9+
- pip
- Internet connection on first page load for Chart.js (CDN)

## Run on Windows
1. Extract the ZIP file.
2. Open the extracted folder in VS Code.
3. Open Terminal in that folder.
4. Create and activate a virtual environment (recommended):

   ```powershell
   py -m venv venv
   .\venv\Scripts\activate
   ```

5. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

6. Start the server:

   ```powershell
   python app.py
   ```

7. Open `http://127.0.0.1:5000` in your browser.

## Features
- FCFS, non-preemptive SJF, preemptive SRTF, Round Robin and non-preemptive Priority scheduling.
- Gantt timeline, completion/turnaround/waiting/response times, average waiting and turnaround times, CPU utilization.
- Rule-based algorithm recommendation with an explanation.
- 1024 MB memory pool with allocation and release.
- Banker's algorithm safety check using available, allocation and maximum matrices.

## Sample CPU input
Click **Load sample data**:
- P1: arrival 0, burst 7, priority 2
- P2: arrival 2, burst 4, priority 1
- P3: arrival 4, burst 1, priority 3
- P4: arrival 5, burst 4, priority 2

## Notes for your project demonstration
- Smaller numeric priority means higher priority.
- SJF and Priority in this version are non-preemptive.
- SRTF is preemptive.
- Memory allocation is a simple first-fit-style capacity demonstration; it models total allocated memory rather than physical address fragmentation.
- The intelligent recommendation is a transparent rule-based heuristic, not machine learning.
- Banker's algorithm checks for a safe sequence; an unsafe state does not necessarily mean a deadlock is already occurring.
