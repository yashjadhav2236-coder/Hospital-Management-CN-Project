# 🏥 Hospital Management System — Computer Networks Project

> A fully functional Hospital Management System built with Python Flask, demonstrating core **Computer Networks** concepts through a real-world web application.

---

## 📌 Project Overview

This project was developed as part of a **Computer Networks** course. It implements a multi-page Hospital Management System that serves as a live demonstration of networking principles — including the Client-Server model, HTTP protocol, REST APIs, TCP/IP sockets, and more — all through a practical, working web application.

---

## 🌐 Networking Concepts Demonstrated

| Concept | Implementation |
|---|---|
| **Client-Server Model** | Browser (client) sends HTTP requests to Flask (server) |
| **HTTP Protocol** | GET, POST, DELETE methods for REST API |
| **TCP/IP** | Flask binds to a TCP socket on port 5000 |
| **REST API** | JSON-based stateless API endpoints |
| **DNS Resolution** | `socket.gethostbyname()` resolves server IP |
| **Ports & Sockets** | Server listens on port 5000; a built-in TCP server runs on port 5001 |
| **Request/Response Cycle** | HTTP headers, status codes (200, 401, 404, 500) |
| **Network Traffic Logging** | Live logging of every HTTP request with method, latency, and status |
| **Data Exchange** | JSON payloads in HTTP body |

---

## 🛠️ Tech Stack

- **Backend:** Python 3, Flask
- **Database:** SQLite (via `sqlite3` module)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (Jinja2 templates)
- **Networking:** HTTP/1.1 over TCP/IP, REST API, JSON
- **Auth:** Session-based login with hashed passwords (`werkzeug.security`)
- **Export:** `.docx` report generation via `python-docx`

---

## 📁 Project Structure

```
hospital_mgmt/
│
├── app.py                  ← Flask Web Server (main entry point)
├── requirements.txt        ← Python dependencies
├── README.md               ← This file
│
├── templates/              ← HTML pages (Jinja2)
│   ├── base.html           ← Shared layout + sidebar
│   ├── dashboard.html      ← Home / stats overview
│   ├── patients.html       ← Patient CRUD interface
│   ├── doctors.html        ← Doctor management
│   ├── appointments.html   ← Appointment scheduling
│   ├── inventory.html      ← Pharmacy inventory
│   ├── analytics.html      ← Charts and analytics
│   ├── network.html        ← Live network info panel
│   ├── net_monitor.html    ← Real-time HTTP traffic monitor
│   ├── net_osi.html        ← OSI model visual explainer
│   ├── net_packet.html     ← Packet structure breakdown
│   ├── net_tcp.html        ← TCP handshake demo
│   ├── net_topology.html   ← Network topology viewer
│   └── net_playground.html ← Interactive networking playground
│
├── static/
│   └── js/
│       └── chart.js        ← Chart rendering for analytics
│
└── instance/
    └── hospital.db         ← SQLite database (auto-created on first run)
```

---

## 🔌 Network Architecture

```
[Browser / Client]
       |
       |  HTTP Request over TCP (Port 5000)
       ↓
[Flask Web Server — app.py]
       |
       |  SQL Query
       ↓
[SQLite Database — hospital.db]
       |
       ↑  Query Result
       |
[Flask renders HTML / JSON response]
       |
       ↑  HTTP Response
       |
[Browser displays page / updates UI]
```

A secondary **raw TCP server** also runs on port `5001` in a background thread, demonstrating socket-level networking independently of HTTP.

---

## 🚀 REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/patients` | List all patients |
| `POST` | `/api/patients` | Add new patient |
| `DELETE` | `/api/patients/<id>` | Delete a patient |
| `POST` | `/api/doctors` | Add a new doctor |
| `POST` | `/api/appointments` | Book an appointment |
| `POST` | `/api/inventory` | Add inventory item |
| `GET` | `/api/stats` | Live patient statistics |
| `GET` | `/api/logs` | Live HTTP traffic logs |
| `GET` | `/api/network-stats` | HTTP method usage counts |

---

## ⚙️ Setup & Run

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/CN_PROJECT.git
cd CN_PROJECT/hospital_mgmt

# 2. (Optional) Create a virtual environment
python -m venv .venv
source .venv/bin/activate      # Linux/Mac
.venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the Flask server
python app.py

# 5. Open in your browser
# http://127.0.0.1:5000
```

---

## 🔐 Default Login

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |

*(Credentials are set up automatically on first run)*

---

## 📊 Features

- **Dashboard** — Overview of total patients, doctors, and appointments
- **Patient Management** — Add, view, and delete patient records
- **Doctor Management** — Manage doctor profiles and specializations
- **Appointment Scheduling** — Book and track appointments
- **Inventory Management** — Track pharmacy stock
- **Analytics** — Charts for patient trends and statistics
- **Network Monitor** — Real-time HTTP request logger showing method, endpoint, status code, and latency
- **Network Lab Pages** — Visual explanations of OSI model, TCP handshake, packet structure, and network topology
- **Export to Word** — Generate `.docx` reports for patient logs

---

## 📚 Course Context

This project was built as part of a **Computer Networks** subject to practically demonstrate how networking concepts are applied in real-world web development — from TCP socket binding and HTTP request/response cycles to REST APIs and live traffic monitoring.

---

*Computer Networks Project — Intermediate Level*
