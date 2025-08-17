from flask import Flask, render_template, request, redirect, url_for, jsonify
from datetime import datetime, timedelta
import os

app = Flask(__name__)

# Machines dictionary
machines = {
    "WM001": {"status": "Idle", "end_time": None, "last_user": None, "duration":0},
    "WM002": {"status": "Idle", "end_time": None, "last_user": None, "duration":0},
    "WM003": {"status": "Idle", "end_time": None, "last_user": None, "duration":0},
}

@app.route('/')
def index():
    now = datetime.now()
    return render_template("index.html", machines=machines, now=now)

@app.route('/scan')
def scan():
    return render_template("scan.html")

@app.route('/update/<machine_id>', methods=['GET', 'POST'])
def update(machine_id):
    machine = machines.get(machine_id)
    if not machine:
        return "Invalid machine ID"

    now = datetime.now()
    if machine['status'] == 'Running' and machine['end_time'] and machine['end_time'] > now:
        return f"Machine {machine_id} is currently running. Update locked until it finishes."

    if request.method == 'POST':
        room_no = request.form.get('room_no')
        status = request.form['status']
        duration = int(request.form.get('duration') or 0)

        machine['last_user'] = room_no
        machine['status'] = status
        if status == "Running":
            machine['end_time'] = datetime.now() + timedelta(minutes=duration)
            machine['duration'] = duration*60  # store duration in seconds for progress bar
        else:
            machine['end_time'] = None
            machine['duration'] = 0

        return redirect(url_for('index'))

    return render_template("update.html", machine_id=machine_id, machine=machine)

@app.route('/status')
def status():
    data = {}
    now = datetime.now()
    for id, m in machines.items():
        if m["status"] == "Running" and m["end_time"]:
            remaining = max(int((m["end_time"] - now).total_seconds()), 0)
        else:
            remaining = None
        data[id] = {"status": m["status"], "remaining": remaining, "duration": m.get("duration",0)}
    return jsonify(data)

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)), debug=True)
