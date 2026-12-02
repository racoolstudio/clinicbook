import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS patients (id INTEGER PRIMARY KEY, name TEXT, email TEXT);
CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY, patient_id INTEGER, starts_at TEXT, therapist TEXT, notes TEXT
);
"""

SEED_PATIENTS = [
    ("Ava Thompson", "ava.thompson@example.com"),
    ("Noah Singh", "noah.singh@example.com"),
    ("Mia Tremblay", "mia.tremblay@example.com"),
    ("Liam O'Connor", "liam.oconnor@example.com"),
]
SEED_APPTS = [
    (1, "2026-12-07T09:00", "Okafor", "Left knee, week 3"),
    (2, "2026-12-07T09:30", "Okafor", "Lower back"),
    (3, "2026-12-07T10:00", "Lindqvist", "Shoulder rehab"),
    (1, "2026-12-14T09:00", "Okafor", "Left knee, week 4"),
    (4, "2026-12-08T13:00", "Lindqvist", "Ankle sprain"),
]


def connect(path: str | Path = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    if conn.execute("SELECT COUNT(*) FROM patients").fetchone()[0] == 0:
        conn.executemany("INSERT INTO patients (name, email) VALUES (?, ?)", SEED_PATIENTS)
        conn.executemany(
            "INSERT INTO appointments (patient_id, starts_at, therapist, notes) VALUES (?, ?, ?, ?)",
            SEED_APPTS,
        )
        conn.commit()
    return conn
