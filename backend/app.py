from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
from datetime import datetime

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": [
    "http://192.168.29.36:3000",
    "http://localhost:3000",
    "http://localhost:8081",
    "exp://192.168.29.36:8081",
    "http://192.168.29.36:8081"
]}})

# Database setup
def init_db():
    conn = sqlite3.connect('events.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        type TEXT NOT NULL,
        date TEXT NOT NULL,
        college_id INTEGER NOT NULL,
        cancelled BOOLEAN DEFAULT 0,
        regs INTEGER DEFAULT 0
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS registrations (
        event_id INTEGER,
        user_id INTEGER,
        registered_at TEXT,
        checked_in BOOLEAN DEFAULT 0,
        PRIMARY KEY (event_id, user_id),
        FOREIGN KEY (event_id) REFERENCES events(id)
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS feedback (
        event_id INTEGER,
        user_id INTEGER,
        rating INTEGER CHECK(rating >= 1 AND rating <= 5),
        PRIMARY KEY (event_id, user_id),
        FOREIGN KEY (event_id) REFERENCES events(id)
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        college_id INTEGER NOT NULL,
        name TEXT NOT NULL
    )''')
    conn.commit()
    conn.close()

init_db()

@app.route("/events", methods=["GET", "POST"])
def handle_events():
    print("Received /events request:", request.method, request.headers.get('Content-Type'), request.get_json(silent=True))
    conn = sqlite3.connect('events.db')
    c = conn.cursor()
    if request.method == "POST":
        if request.headers.get('Content-Type') != 'application/json':
            conn.close()
            return jsonify({"error": "Content-Type must be application/json"}), 415
        data = request.get_json()
        if not all(key in data for key in ["title", "type", "date", "college_id"]):
            conn.close()
            return jsonify({"error": "Missing required fields"}), 400
        event = (data["title"], data["type"], data["date"], int(data["college_id"]))
        c.execute("INSERT INTO events (title, type, date, college_id) VALUES (?, ?, ?, ?)", event)
        event_id = c.lastrowid
        conn.commit()
        c.execute("SELECT * FROM events WHERE id = ?", (event_id,))
        event_data = c.fetchone()
        conn.close()
        return jsonify(event_data), 201

    college_id = request.args.get("college_id", type=int)
    if college_id is not None:
        c.execute("SELECT * FROM events WHERE college_id = ? AND cancelled = 0", (college_id,))
    else:
        c.execute("SELECT * FROM events WHERE cancelled = 0")
    events = [{"id": r[0], "title": r[1], "type": r[2], "date": r[3], "college_id": r[4], "regs": r[5]} for r in c.fetchall()]
    conn.close()
    return jsonify(events)

@app.route("/events/<int:event_id>/register", methods=["POST"])
def register_event(event_id):
    print("Received /register request:", request.headers.get('Content-Type'), request.get_json())
    if request.headers.get('Content-Type') != 'application/json':
        return jsonify({"error": "Content-Type must be application/json"}), 415
    conn = sqlite3.connect('events.db')
    c = conn.cursor()
    data = request.get_json()
    user_id = data.get("user_id")
    c.execute("SELECT * FROM events WHERE id = ? AND cancelled = 0", (event_id,))
    if not c.fetchone():
        conn.close()
        return jsonify({"error": "Event not found or cancelled"}), 404
    c.execute("SELECT * FROM registrations WHERE event_id = ? AND user_id = ?", (event_id, user_id))
    if c.fetchone():
        conn.close()
        return jsonify({"message": "Already registered"})
    c.execute("INSERT INTO registrations (event_id, user_id, registered_at, checked_in) VALUES (?, ?, ?, ?)",
              (event_id, user_id, datetime.now().isoformat(), 0))
    c.execute("UPDATE events SET regs = regs + 1 WHERE id = ?", (event_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Registered successfully"})

@app.route("/events/<int:event_id>/checkin", methods=["POST"])
def checkin_event(event_id):
    print("Received /checkin request:", request.headers.get('Content-Type'), request.get_json())
    if request.headers.get('Content-Type') != 'application/json':
        return jsonify({"error": "Content-Type must be application/json"}), 415
    conn = sqlite3.connect('events.db')
    c = conn.cursor()
    data = request.get_json()
    user_id = data.get("user_id")
    c.execute("SELECT * FROM registrations WHERE event_id = ? AND user_id = ?", (event_id, user_id))
    if not c.fetchone():
        conn.close()
        return jsonify({"error": "User not registered for this event"}), 400
    c.execute("UPDATE registrations SET checked_in = 1 WHERE event_id = ? AND user_id = ?", (event_id, user_id))
    conn.commit()
    conn.close()
    return jsonify({"message": "Check-in successful"})

@app.route("/events/<int:event_id>/feedback", methods=["POST"])
def submit_feedback(event_id):
    print("Received /feedback request:", request.headers.get('Content-Type'), request.get_json())
    if request.headers.get('Content-Type') != 'application/json':
        return jsonify({"error": "Content-Type must be application/json"}), 415
    conn = sqlite3.connect('events.db')
    c = conn.cursor()
    data = request.get_json()
    user_id = data.get("user_id")
    rating = data.get("rating")
    if not (isinstance(rating, int) and 1 <= rating <= 5):
        conn.close()
        return jsonify({"error": "Rating must be between 1 and 5"}), 400
    c.execute("SELECT * FROM registrations WHERE event_id = ? AND user_id = ?", (event_id, user_id))
    if not c.fetchone():
        conn.close()
        return jsonify({"error": "User not registered for this event"}), 400
    c.execute("SELECT * FROM feedback WHERE event_id = ? AND user_id = ?", (event_id, user_id))
    if c.fetchone():
        conn.close()
        return jsonify({"message": "Feedback already submitted"})
    c.execute("INSERT INTO feedback (event_id, user_id, rating) VALUES (?, ?, ?)", (event_id, user_id, rating))
    conn.commit()
    conn.close()
    return jsonify({"message": "Feedback submitted successfully"})

@app.route("/reports/popularity", methods=["GET"])
def popularity_report():
    print("Received /popularity request:", request.args, request.headers)
    conn = sqlite3.connect('events.db')
    c = conn.cursor()
    college_id = request.args.get("college_id", type=int)
    if college_id is None:
        conn.close()
        return jsonify({"error": "college_id required"}), 400
    c.execute("SELECT * FROM events WHERE college_id = ? AND cancelled = 0 ORDER BY regs DESC", (college_id,))
    events = [{"id": r[0], "title": r[1], "type": r[2], "date": r[3], "college_id": r[4], "regs": r[5]} for r in c.fetchall()]
    conn.close()
    return jsonify(events)

@app.route("/reports/student-participation", methods=["GET"])
def student_participation_report():
    print("Received /student-participation request:", request.args, request.headers)
    conn = sqlite3.connect('events.db')
    c = conn.cursor()
    college_id = request.args.get("college_id", type=int)
    if college_id is None:
        conn.close()
        return jsonify({"error": "college_id required"}), 400
    c.execute("""
        SELECT u.id, u.name, COUNT(r.event_id) as events_attended, COUNT(f.event_id) as feedback_submitted
        FROM users u
        LEFT JOIN registrations r ON u.id = r.user_id
        LEFT JOIN events e ON r.event_id = e.id
        LEFT JOIN feedback f ON u.id = f.user_id AND e.id = f.event_id
        WHERE u.college_id = ? AND (e.cancelled = 0 OR e.cancelled IS NULL)
        GROUP BY u.id, u.name
    """, (college_id,))
    report = [{"user_id": r[0], "name": r[1], "events_attended": r[2], "feedback_submitted": r[3]} for r in c.fetchall()]
    conn.close()
    return jsonify(report)

@app.route("/reports/top-students", methods=["GET"])
def top_students_report():
    print("Received /top-students request:", request.args, request.headers)
    conn = sqlite3.connect('events.db')
    c = conn.cursor()
    college_id = request.args.get("college_id", type=int)
    if college_id is None:
        conn.close()
        return jsonify({"error": "college_id required"}), 400
    c.execute("""
        SELECT u.id, u.name, COUNT(r.event_id) as events_attended, COUNT(f.event_id) as feedback_submitted
        FROM users u
        LEFT JOIN registrations r ON u.id = r.user_id
        LEFT JOIN events e ON r.event_id = e.id
        LEFT JOIN feedback f ON u.id = f.user_id AND e.id = f.event_id
        WHERE u.college_id = ? AND (e.cancelled = 0 OR e.cancelled IS NULL)
        GROUP BY u.id, u.name
        ORDER BY events_attended DESC, feedback_submitted DESC
        LIMIT 3
    """, (college_id,))
    report = [{"user_id": r[0], "name": r[1], "events_attended": r[2], "feedback_submitted": r[3]} for r in c.fetchall()]
    conn.close()
    return jsonify(report)

@app.route("/reports/by-type", methods=["GET"])
def reports_by_type():
    print("Received /by-type request:", request.args, request.headers)
    conn = sqlite3.connect('events.db')
    c = conn.cursor()
    college_id = request.args.get("college_id", type=int)
    event_type = request.args.get("type")
    if college_id is None or event_type is None:
        conn.close()
        return jsonify({"error": "college_id and type required"}), 400
    c.execute("SELECT * FROM events WHERE college_id = ? AND type = ? AND cancelled = 0 ORDER BY regs DESC", (college_id, event_type))
    events = [{"id": r[0], "title": r[1], "type": r[2], "date": r[3], "college_id": r[4], "regs": r[5]} for r in c.fetchall()]
    conn.close()
    return jsonify(events)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)