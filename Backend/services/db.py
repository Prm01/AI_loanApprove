"""SQLite storage: one row per application, plus an audit trail of what each agent did.

SQLite needs no server, so the project runs with `pip install` and nothing else.
"""
import json
import sqlite3
import threading
from datetime import datetime, timezone

import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS applications (
    id                 TEXT PRIMARY KEY,
    session_id         TEXT NOT NULL,
    created_at         TEXT NOT NULL,
    name               TEXT NOT NULL,
    phone              TEXT NOT NULL,
    pan                TEXT NOT NULL,
    city               TEXT,
    existing_customer  INTEGER NOT NULL,
    amount             INTEGER NOT NULL CHECK (amount > 0),
    tenure_months      INTEGER NOT NULL CHECK (tenure_months BETWEEN 12 AND 60),
    monthly_salary     INTEGER,
    credit_score       INTEGER NOT NULL,
    pre_approved_limit INTEGER NOT NULL,
    status             TEXT NOT NULL CHECK (status IN ('APPROVED', 'REJECTED')),
    interest_rate      REAL,
    emi                INTEGER,
    reasons            TEXT NOT NULL,
    letter_file        TEXT
);
CREATE INDEX IF NOT EXISTS idx_applications_phone ON applications(phone);

CREATE TABLE IF NOT EXISTS audit_events (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id  TEXT NOT NULL,
    agent       TEXT NOT NULL,
    event       TEXT NOT NULL,
    detail      TEXT,
    created_at  TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_audit_session ON audit_events(session_id);
"""

_lock = threading.Lock()
_conn = None


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect():
    global _conn
    if _conn is None:
        config.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        _conn = sqlite3.connect(config.DB_PATH, check_same_thread=False)
        _conn.row_factory = sqlite3.Row
        _conn.executescript(SCHEMA)
    return _conn


def reset():
    """Close the connection (tests point DB_PATH at a fresh file and call this)."""
    global _conn
    if _conn is not None:
        _conn.close()
        _conn = None


def log_event(session_id: str, agent: str, event: str, detail: dict | None = None):
    with _lock:
        db = connect()
        db.execute(
            "INSERT INTO audit_events (session_id, agent, event, detail, created_at) VALUES (?, ?, ?, ?, ?)",
            (session_id, agent, event, json.dumps(detail or {}), now()),
        )
        db.commit()


def save_application(app: dict):
    cols = list(app.keys())
    with _lock:
        db = connect()
        db.execute(
            f"INSERT INTO applications ({', '.join(cols)}) VALUES ({', '.join('?' for _ in cols)})",
            [json.dumps(v) if isinstance(v, list) else v for v in app.values()],
        )
        db.commit()


def get_application(app_id: str):
    row = connect().execute("SELECT * FROM applications WHERE id = ?", (app_id,)).fetchone()
    if row is None:
        return None
    data = dict(row)
    data["reasons"] = json.loads(data["reasons"])
    data["existing_customer"] = bool(data["existing_customer"])
    data["audit"] = [
        dict(r, detail=json.loads(r["detail"] or "{}"))
        for r in connect().execute(
            "SELECT agent, event, detail, created_at FROM audit_events WHERE session_id = ? ORDER BY id",
            (data["session_id"],),
        )
    ]
    return data
