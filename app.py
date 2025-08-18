from flask import Flask, render_template, request, redirect, url_for, jsonify
from datetime import datetime, timedelta
import os

app = Flask(__name__)

# 12 machines: Ground / 1st / 2nd floors, Wings 1-4
machines = {
    "WM001": {"name":"Ground - Wing 1", "status":"Idle", "end_time":None, "last_user":None, "duration":0},
    "WM002": {"name":"Ground - Wing 2", "status":"Idle", "end_time":None, "last_user":None, "duration":0},
    "WM003": {"name":"Ground - Wing 3", "status":"Idle", "end_time":None, "last_user":None, "duration":0},
    "WM004": {"name":"Ground - Wing 4", "status":"Idle", "end_time":None, "last_user":None, "duration":0},
    
    "WM005": {"name":"1st Floor - Wing 1", "status":"Idle", "end_time":None, "last_user":None, "duration":0},
    "WM006": {"name":"1st Floor - Wing 2", "status":"Idle", "end_time":None, "last_user":None, "duration":0},
    "WM007": {"name":"1st Floor - Wing 3", "status":"Idle", "end_time":None, "last_user":None, "duration":0},
    "WM008": {"name":"1st Floor - Wing 4", "status":"Idle", "end_time":None, "last_user":None, "duration":0},
    
    "WM009": {"name":"2nd Floor - Wing 1", "status":"Idle", "end_time":None, "last_user":None, "duration":0},
    "WM010": {"name":"2nd Floor - Wing 2", "status":"Idle", "end_time":None, "last_user":None, "duration":0},
    "WM011": {"name":"2nd Floor - Wing 3", "status":"Idle", "end_time":None, "last_user":None, "duration":0},
    "WM012": {"name":"2nd Floor - Wing 4", "status":"Idle", "end_time":None, "last_user":None, "duration":0},
}

@app.route('/')
def index():
    now = datetime.now()
    return render_template("index.html", machines=machines, now=now)

@app.route('/scan')
def scan():
    return render_template("scan.html")

@app.route('/update/<machine_id>', methods=['GET','POST'])
def update(machine_id):
    machine = machines.get(machine_id)
    if not machine:
        return "Invalid machine ID"

    now = datetime.now()
    if machine['status']=="Running" and machine['end_time'] and machine['end_time']>now:
        return f"Machine {machine_id} is currently running. Update locked until it finishes."

    if request.method=='POST':
        room_no = request.form.get('room_no')
        status = request.form['status']
        duration = int(request.form.get('duration') or 0)

        if status not in ["Idle","Running"]:
            return "Invalid status"

        if status=="Running":
            machine['last_user'] = room_no
            machine['status'] = "Running"
            machine['end_time'] = datetime.now() + timedelta(minutes=duration)
            machine['duration'] = duration * 60
        else:  # Idle
            machine['status'] = "Idle"
            machine['end_time'] = None
            machine['duration'] = 0

        return redirect(url_for('index'))

    return render_template("update.html", machine_id=machine_id, machine=machine)

@app.route('/status')
def status():
    data = {}
    now = datetime.now()
    for id, m in machines.items():
        # Auto-update status if timer expired
        if m["status"]=="Running" and m["end_time"] and m["end_time"] <= now:
            m["status"] = "Idle"
            m["end_time"] = None
            m["duration"] = 0

        remaining = int((m["end_time"]-now).total_seconds()) if m["status"]=="Running" and m["end_time"] else None
        data[id] = {
            "status": m["status"],
            "remaining": remaining,
            "duration": m.get("duration",0),
            "last_user": m.get("last_user")
        }
    return jsonify(data)

if __name__=="__main__":
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT",5000)), debug=True)
