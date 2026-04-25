# Hospital Management System - Web Server
### Computer Networks Project | Python Flask

---

## Project Overview

This project demonstrates core **Computer Networks** concepts through a fully functional
Hospital Management System built on a **Flask Web Server**.

---

## Networking Concepts Demonstrated

| Concept              | Implementation                                      |
|----------------------|-----------------------------------------------------|
| Client-Server Model  | Browser (client) sends HTTP requests to Flask (server) |
| HTTP Protocol        | GET, POST, DELETE methods for REST API              |
| TCP/IP               | Flask binds to a TCP socket on port 5000            |
| REST API             | JSON-based stateless API endpoints                  |
| DNS Resolution       | `socket.gethostbyname()` resolves server IP         |
| Ports & Sockets      | Server listens on port 5000, each client = new socket |
| Request/Response     | HTTP headers, status codes (200, 404, 500)          |
| Data Exchange        | JSON payloads in HTTP body                          |

---

## Project Structure

```
hospital_mgmt/
│
├── app.py                  ← Flask Web Server (main file)
├── requirements.txt        ← Python dependencies
├── README.md               ← This file
│
├── templates/              ← HTML pages (Jinja2)
│   ├── base.html           ← Shared layout + sidebar
│   ├── dashboard.html      ← Home / stats
│   ├── patients.html       ← Patient CRUD
│   ├── doctors.html        ← Doctor management
│   ├── appointments.html   ← Appointment scheduling
│   ├── inventory.html      ← Pharmacy inventory
│   └── network.html        ← Live network info
│
└── instance/
    └── hospital.db         ← SQLite database (auto-created)
```

---

## Setup & Run

```bash
# 1. Install Python 3.8+, then:
pip install flask

# 2. Run the server
python app.py

# 3. Open in browser
http://127.0.0.1:5000
```

---

## REST API Endpoints

| Method | Endpoint              | Description           |
|--------|-----------------------|-----------------------|
| GET    | /api/patients         | List all patients     |
| POST   | /api/patients         | Add new patient       |
| DELETE | /api/patients/<id>    | Delete patient        |
| POST   | /api/doctors          | Add new doctor        |
| POST   | /api/appointments     | Book appointment      |
| POST   | /api/inventory        | Add inventory item    |
| GET    | /api/stats            | Live patient stats    |

---

## Network Architecture

```
[Browser / Client]
       |
       | HTTP Request (TCP Port 5000)
       ↓
[Flask Web Server — app.py]
       |
       | SQL Query
       ↓
[SQLite Database — hospital.db]
       |
       ↑ Query Result
       |
[Flask renders HTML / JSON]
       |
       ↑ HTTP Response
       |
[Browser displays page]
```

---

## Tech Stack

- **Backend**: Python 3, Flask (Web Server)
- **Database**: SQLite (via sqlite3 module)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Networking**: HTTP/1.1 over TCP/IP, REST API, JSON

---

*Computer Networks Project — Intermediate Level*
