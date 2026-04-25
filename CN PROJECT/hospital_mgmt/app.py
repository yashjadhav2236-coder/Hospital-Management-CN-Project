"""
Hospital Management System - Web Server
Computer Networks Project | Python Flask
Demonstrates: Client-Server Architecture, HTTP Methods, REST API, TCP/IP
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, session, send_from_directory, flash
from datetime import datetime, timedelta
import sqlite3
import os
import socket
import hashlib
import threading
import time
import subprocess
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from docx import Document
import urllib.parse

app = Flask(__name__)
app.secret_key = "hospital_network_project_2024"

DB_PATH = os.path.join(os.path.dirname(__file__), "instance", "hospital.db")
EXPORT_FOLDER = os.path.join(os.path.dirname(__file__), 'exports')
os.makedirs(EXPORT_FOLDER, exist_ok=True)

# ─────────────────────────────────────────────
# NETWORK LAB STATE & BACKGROUND TASKS
# ─────────────────────────────────────────────

NETWORK_LOGS = []
NETWORK_STATS = {"GET": 0, "POST": 0, "DELETE": 0, "OTHER": 0}

# Authentication decorators
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            if request.path.startswith('/api/'):
                return jsonify({'error': 'Authentication required'}), 401
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'role' not in session or session['role'] != 'Admin':
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@app.before_request
def start_timer():
    request._start_time = time.time()

@app.after_request
def log_network_traffic(response):
    # Only log if it's not the /api/logs polling endpoint to avoid log looping
    if request.path != "/api/logs":
        method = request.method
        if method in NETWORK_STATS:
            NETWORK_STATS[method] += 1
        else:
            NETWORK_STATS["OTHER"] += 1
            
        latency_ms = round((time.time() - getattr(request, '_start_time', time.time())) * 1000, 2)
        
        # Keep recent 50 logs
        if len(NETWORK_LOGS) >= 50:
            NETWORK_LOGS.pop(0)
            
        NETWORK_LOGS.append({
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "client_ip": request.remote_addr,
            "method": method,
            "endpoint": request.path,
            "status": response.status_code,
            "latency": latency_ms
        })
    return response

# TCP Background Server
TCP_PORT = 5001

def run_tcp_server():
    try:
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("0.0.0.0", TCP_PORT))
        server.listen(5)
        print(f"[*] Built-in TCP Server started on port {TCP_PORT}")
        
        while True:
            client, addr = server.accept()
            try:
                data = client.recv(1024)
                if data:
                    msg = data.decode("utf-8", errors="ignore").strip()
                    response = f"Server received '{msg}'. Have a nice day!"
                    client.sendall(response.encode("utf-8"))
            except Exception:
                pass
            finally:
                client.close()
    except Exception as e:
        print(f"[!] TCP Server Error: {e}")

# Start the TCP server as a background daemon
threading.Thread(target=run_tcp_server, daemon=True).start()

# ─────────────────────────────────────────────
# DATABASE SETUP
# ─────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        phone TEXT,
        disease TEXT,
        doctor_id INTEGER,
        ward TEXT,
        status TEXT DEFAULT 'Admitted',
        admitted_on TEXT,
        category TEXT DEFAULT 'General'
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS doctors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        specialization TEXT,
        phone TEXT,
        available TEXT DEFAULT 'Yes'
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_name TEXT NOT NULL,
        doctor_id INTEGER,
        date TEXT,
        time TEXT,
        reason TEXT,
        status TEXT DEFAULT 'Scheduled'
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS inventory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item TEXT NOT NULL,
        category TEXT,
        quantity INTEGER,
        unit TEXT
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL
    )""")

    # Seed doctors
    c.execute("SELECT COUNT(*) FROM doctors")
    if c.fetchone()[0] == 0:
        doctors = [
            ("Dr. Priya Sharma", "Cardiology", "9876543210", "Yes"),
            ("Dr. Arjun Mehta", "Neurology", "9876543211", "Yes"),
            ("Dr. Sunita Rao", "Pediatrics", "9876543212", "Yes"),
            ("Dr. Kiran Patel", "Orthopedics", "9876543213", "No"),
        ]
        c.executemany("INSERT INTO doctors (name, specialization, phone, available) VALUES (?,?,?,?)", doctors)

    # Seed patients
    c.execute("SELECT COUNT(*) FROM patients")
    if c.fetchone()[0] == 0:
        patients = [
            ("Ravi Kumar", 45, "Male", "9988776655", "Hypertension", 1, "Ward A", "Admitted", "2024-12-01", "General"),
            ("Meena Joshi", 32, "Female", "9911223344", "Fracture", 4, "Ward B", "Admitted", "2024-12-03", "General"),
            ("Anil Desai", 60, "Male", "9933445566", "Cardiac Issue", 1, "ICU", "Critical", "2024-12-05", "ICU"),
        ]
        c.executemany("INSERT INTO patients (name, age, gender, phone, disease, doctor_id, ward, status, admitted_on, category) VALUES (?,?,?,?,?,?,?,?,?,?)", patients)

    # Seed inventory
    c.execute("SELECT COUNT(*) FROM inventory")
    if c.fetchone()[0] == 0:
        items = [
            ("Paracetamol 500mg", "Medicine", 500, "Tablets"),
            ("Surgical Gloves", "Equipment", 200, "Pairs"),
            ("IV Saline", "Fluids", 80, "Bottles"),
            ("Bandages", "Supplies", 300, "Rolls"),
            ("Syringes", "Equipment", 150, "Units"),
        ]
        c.executemany("INSERT INTO inventory (item, category, quantity, unit) VALUES (?,?,?,?)", items)

    # Seed users
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        users = [
            ("admin", generate_password_hash("admin123"), "Admin"),
            ("doctor1", generate_password_hash("doc123"), "Doctor"),
            ("staff1", generate_password_hash("staff123"), "Staff"),
        ]
        c.executemany("INSERT INTO users (username, password_hash, role) VALUES (?,?,?)", users)

    conn.commit()
    conn.close()

# ─────────────────────────────────────────────
# AUTHENTICATION ROUTES
# ─────────────────────────────────────────────

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        # Validation
        errors = []
        if not username or len(username) < 3:
            errors.append("Username must be at least 3 characters")
        if not password or len(password) < 6:
            errors.append("Password must be at least 6 characters")
        
        if errors:
            return render_template('login.html', error='; '.join(errors))
        
        # Sanitize username
        username = username[:50]
        
        conn = get_db()
        try:
            user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
            if user and check_password_hash(user['password_hash'], password):
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['role'] = user['role']
                return redirect(url_for('dashboard'))
            return render_template('login.html', error='Invalid credentials')
        finally:
            conn.close()
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    session.clear()
    return redirect(url_for('login'))

# ─────────────────────────────────────────────
# ROUTES — PAGES
# ─────────────────────────────────────────────

@app.route("/")
@login_required
def dashboard():
    conn = get_db()
    patients = conn.execute("SELECT COUNT(*) as c FROM patients").fetchone()["c"]
    doctors  = conn.execute("SELECT COUNT(*) as c FROM doctors").fetchone()["c"]
    appts    = conn.execute("SELECT COUNT(*) as c FROM appointments").fetchone()["c"]
    critical = conn.execute("SELECT COUNT(*) as c FROM patients WHERE status='Critical'").fetchone()["c"]
    conn.close()
    return render_template("dashboard.html",
        patients=patients, doctors=doctors,
        appointments=appts, critical=critical,
        server_ip=socket.gethostbyname(socket.gethostname()),
        server_host=socket.gethostname(),
        username=session.get('username'),
        role=session.get('role')
    )

@app.route("/patients")
@login_required
def patients():
    conn = get_db()
    rows = conn.execute("""
        SELECT p.*, d.name as doctor_name
        FROM patients p LEFT JOIN doctors d ON p.doctor_id = d.id
        ORDER BY p.id DESC
    """).fetchall()
    doctors = conn.execute("SELECT * FROM doctors").fetchall()
    conn.close()
    return render_template("patients.html", patients=rows, doctors=doctors)

@app.route("/doctors")
@login_required
def doctors():
    conn = get_db()
    rows = conn.execute("SELECT * FROM doctors ORDER BY id").fetchall()
    conn.close()
    return render_template("doctors.html", doctors=rows)

@app.route("/appointments")
@login_required
def appointments():
    conn = get_db()
    rows  = conn.execute("SELECT a.*, d.name as doctor_name FROM appointments a LEFT JOIN doctors d ON a.doctor_id = d.id ORDER BY a.id DESC").fetchall()
    docs  = conn.execute("SELECT * FROM doctors").fetchall()
    conn.close()
    return render_template("appointments.html", appointments=rows, doctors=docs)

@app.route("/inventory")
@login_required
def inventory():
    conn = get_db()
    rows = conn.execute("SELECT * FROM inventory ORDER BY category").fetchall()
    conn.close()
    return render_template("inventory.html", inventory=rows)

@app.route("/network")
@login_required
def network_info():
    """Shows networking concepts in action."""
    info = {
        "server_ip":   socket.gethostbyname(socket.gethostname()),
        "hostname":    socket.gethostname(),
        "port":        5000,
        "protocol":    "HTTP/1.1 over TCP/IP",
        "method":      request.method,
        "client_ip":   request.remote_addr,
        "user_agent":  request.headers.get("User-Agent", "Unknown"),
        "request_url": request.url,
        "headers":     dict(request.headers),
    }
    return render_template("network.html", info=info)

# ─────────────────────────────────────────────
# ANALYTICS
# ─────────────────────────────────────────────

@app.route('/analytics')
@login_required
def analytics():
    return render_template('analytics.html')

@app.route('/api/analytics')
@login_required
def api_analytics():
    conn = get_db()
    diseases = {}
    rows = conn.execute("SELECT disease, COUNT(*) AS count FROM patients WHERE disease IS NOT NULL AND disease != '' GROUP BY disease").fetchall()
    for row in rows:
        diseases[row['disease']] = row['count']

    categories = {}
    rows = conn.execute("SELECT category, COUNT(*) AS count FROM patients GROUP BY category").fetchall()
    for row in rows:
        categories[row['category']] = row['count']

    conn.close()
    return jsonify({'diseases': diseases, 'categories': categories})

@app.route('/export/patient-report')
@login_required
def export_patient_report():
    report_type = request.args.get('type', 'daily')
    if report_type == 'weekly':
        return redirect(url_for('export_weekly_patients'))
    else:
        return redirect(url_for('export_daily_patients'))

# ─────────────────────────────────────────────
# REST API ENDPOINTS (JSON)
# ─────────────────────────────────────────────

@app.route("/api/patients", methods=["GET"])
@login_required
def api_patients():
    conn = get_db()
    rows = conn.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/patients", methods=["POST"])
@login_required
def api_add_patient():
    data = request.get_json() or request.form
    
    # Validation
    errors = []
    
    name = data.get("name", "").strip()
    if not name or len(name) < 3:
        errors.append("Name must be at least 3 characters")
    
    try:
        age = int(data.get("age", 0))
        if age < 0 or age > 120:
            errors.append("Age must be between 0 and 120")
    except (ValueError, TypeError):
        errors.append("Age must be a valid number")
    
    gender = data.get("gender", "").strip()
    if gender not in ["Male", "Female", "Other"]:
        errors.append("Invalid gender selection")
    
    phone = data.get("phone", "").strip()
    if not phone or not phone.isdigit() or len(phone) != 10:
        errors.append("Phone must be exactly 10 digits")
    
    disease = data.get("disease", "").strip()
    if not disease:
        errors.append("Disease is required")
    
    try:
        doctor_id = int(data.get("doctor_id", 0))
        if doctor_id <= 0:
            errors.append("Please select a valid doctor")
    except (ValueError, TypeError):
        errors.append("Invalid doctor selection")
    
    ward = data.get("ward", "").strip()
    if ward not in ["Ward A", "Ward B", "Ward C", "ICU"]:
        errors.append("Invalid ward selection")
    
    status = data.get("status", "").strip()
    if status not in ["Admitted", "Discharged", "Critical"]:
        errors.append("Invalid status selection")
    
    if errors:
        return jsonify({"success": False, "error": "; ".join(errors)}), 400
    
    # Sanitize inputs
    name = name[:100]  # Limit name length
    disease = disease[:200]  # Limit disease length
    
    conn = get_db()
    try:
        conn.execute("""
            INSERT INTO patients (name, age, gender, phone, disease, doctor_id, ward, status, admitted_on)
            VALUES (?,?,?,?,?,?,?,?,?)
        """, (
            name, age, gender, phone, disease, doctor_id, ward, status,
            datetime.now().strftime("%Y-%m-%d")
        ))
        conn.commit()
        return jsonify({"success": True, "message": "Patient added successfully"})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "error": "Database error occurred"}), 500
    finally:
        conn.close()

@app.route("/api/patients/<int:pid>", methods=["DELETE"])
@admin_required
def api_delete_patient(pid):
    conn = get_db()
    conn.execute("DELETE FROM patients WHERE id=?", (pid,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route("/api/doctors", methods=["POST"])
@login_required
def api_add_doctor():
    data = request.get_json() or request.form
    
    # Validation
    errors = []
    
    name = data.get("name", "").strip()
    if not name or len(name) < 3:
        errors.append("Name must be at least 3 characters")
    
    specialization = data.get("specialization", "").strip()
    if not specialization or len(specialization) < 2:
        errors.append("Specialization must be at least 2 characters")
    
    phone = data.get("phone", "").strip()
    if not phone or not phone.isdigit() or len(phone) != 10:
        errors.append("Phone must be exactly 10 digits")
    
    available = data.get("available", "").strip()
    if available not in ["Yes", "No"]:
        errors.append("Availability must be Yes or No")
    
    if errors:
        return jsonify({"success": False, "error": "; ".join(errors)}), 400
    
    # Sanitize inputs
    name = name[:100]
    specialization = specialization[:100]
    
    conn = get_db()
    try:
        conn.execute("INSERT INTO doctors (name, specialization, phone, available) VALUES (?,?,?,?)",
            (name, specialization, phone, available))
        conn.commit()
        return jsonify({"success": True, "message": "Doctor added successfully"})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "error": "Database error occurred"}), 500
    finally:
        conn.close()

@app.route("/api/appointments", methods=["POST"])
@login_required
def api_add_appointment():
    data = request.get_json() or request.form
    
    # Validation
    errors = []
    
    patient_name = data.get("patient_name", "").strip()
    if not patient_name or len(patient_name) < 3:
        errors.append("Patient name must be at least 3 characters")
    
    try:
        doctor_id = int(data.get("doctor_id", 0))
        if doctor_id <= 0:
            errors.append("Please select a valid doctor")
    except (ValueError, TypeError):
        errors.append("Invalid doctor selection")
    
    date = data.get("date", "").strip()
    if not date:
        errors.append("Date is required")
    else:
        try:
            appointment_date = datetime.strptime(date, "%Y-%m-%d").date()
            today = datetime.now().date()
            if appointment_date < today:
                errors.append("Appointment date cannot be in the past")
        except ValueError:
            errors.append("Invalid date format")
    
    time = data.get("time", "").strip()
    if not time:
        errors.append("Time is required")
    else:
        try:
            datetime.strptime(time, "%H:%M")
        except ValueError:
            errors.append("Invalid time format")
    
    reason = data.get("reason", "").strip()
    if not reason or len(reason) < 5:
        errors.append("Reason must be at least 5 characters")
    
    if errors:
        return jsonify({"success": False, "error": "; ".join(errors)}), 400
    
    # Sanitize inputs
    patient_name = patient_name[:100]
    reason = reason[:200]
    
    conn = get_db()
    try:
        conn.execute("INSERT INTO appointments (patient_name, doctor_id, date, time, reason) VALUES (?,?,?,?,?)",
            (patient_name, doctor_id, date, time, reason))
        conn.commit()
        return jsonify({"success": True, "message": "Appointment booked successfully"})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "error": "Database error occurred"}), 500
    finally:
        conn.close()

@app.route("/api/inventory", methods=["POST"])
@login_required
def api_add_inventory():
    data = request.get_json() or request.form
    
    # Validation
    errors = []
    
    item = data.get("item", "").strip()
    if not item or len(item) < 2:
        errors.append("Item name must be at least 2 characters")
    
    category = data.get("category", "").strip()
    if category not in ["Medicine", "Equipment", "Fluids", "Supplies"]:
        errors.append("Invalid category selection")
    
    unit = data.get("unit", "").strip()
    if not unit or len(unit) < 2:
        errors.append("Unit must be at least 2 characters")
    
    try:
        quantity = int(data.get("quantity", 0))
        if quantity < 0 or quantity > 10000:
            errors.append("Quantity must be between 0 and 10000")
    except (ValueError, TypeError):
        errors.append("Quantity must be a valid number")
    
    if errors:
        return jsonify({"success": False, "error": "; ".join(errors)}), 400
    
    # Sanitize inputs
    item = item[:100]
    unit = unit[:50]
    
    conn = get_db()
    try:
        conn.execute("INSERT INTO inventory (item, category, quantity, unit) VALUES (?,?,?,?)",
            (item, category, quantity, unit))
        conn.commit()
        return jsonify({"success": True, "message": "Item added successfully"})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "error": "Database error occurred"}), 500
    finally:
        conn.close()

@app.route("/api/stats")
def api_stats():
    conn = get_db()
    admitted = conn.execute("SELECT COUNT(*) as c FROM patients WHERE status='Admitted'").fetchone()["c"]
    critical  = conn.execute("SELECT COUNT(*) as c FROM patients WHERE status='Critical'").fetchone()["c"]
    discharged= conn.execute("SELECT COUNT(*) as c FROM patients WHERE status='Discharged'").fetchone()["c"]
    conn.close()
    return jsonify({"admitted": admitted, "critical": critical, "discharged": discharged})

# ─────────────────────────────────────────────
# NETWORKS LAB - VIEW ROUTES
# ─────────────────────────────────────────────

@app.route("/net/monitor")
@login_required
def net_monitor():
    return render_template("net_monitor.html")

@app.route("/net/tcp")
@login_required
def net_tcp():
    return render_template("net_tcp.html")

@app.route("/net/packet")
@login_required
def net_packet():
    return render_template("net_packet.html")

@app.route("/net/osi")
@login_required
def net_osi():
    return render_template("net_osi.html")

@app.route("/net/topology")
@login_required
def net_topology():
    return render_template("net_topology.html")

@app.route("/net/playground")
@login_required
def net_playground():
    return render_template("net_playground.html")

# ─────────────────────────────────────────────
# PATIENT REPORT EXPORT
# ─────────────────────────────────────────────

def export_patients_to_docx(patients, filename):
    doc = Document()
    doc.add_heading('Patient Report', 0)
    table = doc.add_table(rows=1, cols=6)
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Name'
    hdr_cells[1].text = 'Age'
    hdr_cells[2].text = 'Gender'
    hdr_cells[3].text = 'Disease'
    hdr_cells[4].text = 'Category'
    hdr_cells[5].text = 'Date of Admission'
    for patient in patients:
        row_cells = table.add_row().cells
        row_cells[0].text = patient['name']
        row_cells[1].text = str(patient['age'])
        row_cells[2].text = patient['gender']
        row_cells[3].text = patient['disease'] or 'N/A'
        row_cells[4].text = patient['category']
        row_cells[5].text = patient['admitted_on']
    doc.save(os.path.join(EXPORT_FOLDER, filename))

@app.route('/export/patients/daily')
@login_required
def export_daily_patients():
    today = datetime.now().strftime('%Y-%m-%d')
    filename = f'patients_{today}.docx'
    conn = get_db()
    patients = conn.execute("SELECT * FROM patients WHERE admitted_on = ?", (today,)).fetchall()
    conn.close()
    export_patients_to_docx(patients, filename)
    return send_from_directory(EXPORT_FOLDER, filename, as_attachment=True)

@app.route('/export/patients/weekly')
@login_required
def export_weekly_patients():
    now = datetime.now()
    start_of_week = now - timedelta(days=now.weekday())
    end_of_week = start_of_week + timedelta(days=6)
    start_date = start_of_week.strftime('%Y-%m-%d')
    end_date = end_of_week.strftime('%Y-%m-%d')
    filename = f'patients_week_{now.isocalendar()[1]}.docx'
    conn = get_db()
    patients = conn.execute("SELECT * FROM patients WHERE admitted_on BETWEEN ? AND ?", (start_date, end_date)).fetchall()
    conn.close()
    export_patients_to_docx(patients, filename)
    return send_from_directory(EXPORT_FOLDER, filename, as_attachment=True)

# ─────────────────────────────────────────────
# NETWORKS LAB - API ENDPOINTS
# ─────────────────────────────────────────────

@app.route("/api/logs", methods=["GET"])
def get_network_logs():
    return jsonify({
        "logs": list(reversed(NETWORK_LOGS)),  # newest first
        "stats": NETWORK_STATS
    })

@app.route("/api/logs/clear", methods=["POST"])
def clear_network_logs():
    global NETWORK_LOGS
    NETWORK_LOGS = []
    return jsonify({"success": True})

@app.route("/api/socket/send", methods=["POST"])
def socket_send():
    data = request.get_json() or {}
    msg = data.get("message", "")
    if not msg:
        return jsonify({"error": "No message provided"}), 400
        
    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.settimeout(3.0)
        client.connect(("127.0.0.1", TCP_PORT))
        
        raw_data = msg.encode("utf-8")
        bytes_sent = len(raw_data)
        client.sendall(raw_data)
        
        resp_data = client.recv(1024)
        bytes_recv = len(resp_data)
        client.close()
        
        return jsonify({
            "success": True,
            "response": resp_data.decode("utf-8", errors="ignore"),
            "bytes_sent": bytes_sent,
            "bytes_recv": bytes_recv,
            "server_ip": "127.0.0.1",
            "server_port": TCP_PORT,
            "client_ip": client.getsockname()[0],
            "client_port": client.getsockname()[1]
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/tools/dns", methods=["POST"])
def tools_dns():
    data = request.get_json() or {}
    domain = data.get("domain", "").strip()
    try:
        hostname, aliaslist, ipaddrlist = socket.gethostbyname_ex(domain)
        return jsonify({"success": True, "ips": ipaddrlist, "aliases": aliaslist, "hostname": hostname})
    except socket.gaierror as e:
        return jsonify({"error": f"DNS Lookup failed: {e}"})
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route("/api/tools/ping", methods=["POST"])
def tools_ping():
    data = request.get_json() or {}
    host = data.get("host", "").strip()
    try:
        result = subprocess.run(["ping", "-n", "4", host], capture_output=True, text=True, timeout=12)
        return jsonify({"success": True, "output": result.stdout})
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Ping command timed out."})
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route("/api/tools/scan", methods=["POST"])
def tools_scan():
    data = request.get_json() or {}
    host = data.get("host", "127.0.0.1").strip()
    ports_to_scan = [21, 22, 53, 80, 443, 3306, 5000, 5001]
    results = {}
    
    for p in ports_to_scan:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.5)
        result = sock.connect_ex((host, p))
        results[p] = "Open" if result == 0 else "Closed"
        sock.close()
        
    return jsonify({"success": True, "scan_results": results})

@app.route("/api/tools/http", methods=["POST"])
def tools_http():
    data = request.get_json() or {}
    method = data.get("method", "GET").upper()
    target = data.get("endpoint", "/")
    
    raw_req = f"{method} {target} HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n"
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2.0)
        sock.connect(("127.0.0.1", 5000))
        sock.sendall(raw_req.encode())
        response = sock.recv(4096).decode("utf-8", errors="ignore")
        sock.close()
        return jsonify({"success": True, "raw_request": raw_req, "raw_response": response})
    except Exception as e:
        return jsonify({"error": str(e)})

# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    init_db()
    print("\n" + "="*55)
    print("  🏥 Hospital Management System — Web Server")
    print("  Computer Networks Project | Flask + SQLite")
    print("="*55)
    print(f"  Server IP   : {socket.gethostbyname(socket.gethostname())}")
    print(f"  Hostname    : {socket.gethostname()}")
    print(f"  Protocol    : HTTP over TCP/IP")
    print(f"  Port        : 5000")
    print(f"  URL         : http://127.0.0.1:5000")
    print("="*55 + "\n")
    app.run(debug=True, host="0.0.0.0", port=5000)
