import os
import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)

DB_PATH = os.getenv("DB_PATH", "/data/cyborg.db")

def get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn

def init_db():
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT,
            payload TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    return {"status": "Cyborg running"}

@app.route("/event", methods=["POST"])
def event():
    data = request.json or {}
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO events(type, payload) VALUES (?,?)",
        (data.get("type"), data.get("payload"))
    )
    conn.commit()
    conn.close()
    return {"ok": True}

@app.route("/events")
def events():
    conn = get_conn()
    rows = conn.execute(
        "SELECT id,type,payload,created_at FROM events ORDER BY id DESC LIMIT 50"
    ).fetchall()
    conn.close()

    return [
        {"id": r[0], "type": r[1], "payload": r[2], "created": r[3]}
        for r in rows
    ]

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
