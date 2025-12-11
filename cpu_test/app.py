from flask import Flask, render_template, request
import copy

app = Flask(__name__)

class Process:
    def __init__(self, pid, at, bt, priority=1):
        self.pid = pid
        self.at = at
        self.bt = bt
        self.priority = priority
        self.remaining = bt
        self.ct = 0
        self.tat = 0
        self.wt = 0
        self.rt = -1

# ================= FCFS =================
def fcfs(processes):
    processes.sort(key=lambda x: x.at)
    time = 0
    gantt = []

    for p in processes:
        if time < p.at:
            time = p.at
        p.rt = time - p.at
        start = time
        time += p.bt
        p.ct = time
        p.tat = p.ct - p.at
        p.wt = p.tat - p.bt
        gantt.append({'pid': p.pid, 'start': start, 'end': time})

    return processes, gantt

# ================= SJF (Non-Preemptive) =================
def sjf(processes):
    n = len(processes)
    time = 0
    done = 0
    gantt = []
    completed = [False]*n

    while done < n:
        ready = [i for i, p in enumerate(processes) if p.at <= time and not completed[i]]
        if not ready:
            time += 1
            continue
        idx = min(ready, key=lambda i: processes[i].bt)
        p = processes[idx]
        if p.rt == -1:
            p.rt = time - p.at
        start = time
        time += p.bt
        p.remaining = 0
        p.ct = time
        p.tat = p.ct - p.at
        p.wt = p.tat - p.bt
        gantt.append({'pid': p.pid, 'start': start, 'end': time})
        completed[idx] = True
        done += 1
    return processes, gantt

# ================= Round Robin =================
def round_robin(processes, quantum):
    processes.sort(key=lambda x: x.at)
    time = 0
    gantt = []
    queue = []
    idx = 0
    n = len(processes)

    if n > 0 and processes[0].at <= time:
        queue.append(0)
        idx = 1

    while queue or idx < n:
        if not queue:
            time = processes[idx].at
            queue.append(idx)
            idx += 1

        i = queue.pop(0)
        p = processes[i]

        if p.rt == -1:
            p.rt = time - p.at

        start = time
        run_time = min(quantum, p.remaining)
        p.remaining -= run_time
        time += run_time

        gantt.append({'pid': p.pid, 'start': start, 'end': time})

        while idx < n and processes[idx].at <= time:
            queue.append(idx)
            idx += 1

        if p.remaining > 0:
            queue.append(i)
        else:
            p.ct = time
            p.tat = p.ct - p.at
            p.wt = p.tat - p.bt

    return processes, gantt

# ================= Flask Routes =================
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        algorithm = request.form.get('algorithm')
        quantum = int(request.form.get('quantum', 2))
        # Parse processes from form table
        processes = []
        pids = request.form.getlist('pid')
        ats = request.form.getlist('at')
        bts = request.form.getlist('bt')
        priorities = request.form.getlist('priority')

        for i in range(len(pids)):
            if pids[i].strip() == '':
                continue
            at = int(ats[i])
            bt = int(bts[i])
            priority = int(priorities[i]) if priorities[i] else 1
            processes.append(Process(pids[i], at, bt, priority))

        if not processes:
            return render_template('index.html', error="Please enter at least one process")

        procs = copy.deepcopy(processes)

        if algorithm == "FCFS":
            result_procs, gantt = fcfs(procs)
        elif algorithm == "SJF":
            result_procs, gantt = sjf(procs)
        elif algorithm == "RR":
            result_procs, gantt = round_robin(procs, quantum)
        else:
            return render_template('index.html', error="Invalid algorithm")

        avg_wt = sum(p.wt for p in result_procs) / len(result_procs)
        avg_tat = sum(p.tat for p in result_procs) / len(result_procs)

        return render_template('index.html',
                               processes=result_procs,
                               gantt=gantt,
                               avg_wt=round(avg_wt,2),
                               avg_tat=round(avg_tat,2),
                               algorithm=algorithm,
                               quantum=quantum)
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)
