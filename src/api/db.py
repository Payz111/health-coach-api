import os
import sqlite3

DATABASE_URL = os.environ.get("DATABASE_URL", "health_coach.db")

_conn = sqlite3.connect(DATABASE_URL, check_same_thread=False)
_conn.row_factory = sqlite3.Row

with _conn:
    _conn.execute(
        """
        CREATE TABLE IF NOT EXISTS workouts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            duration_min INTEGER NOT NULL,
            rpe INTEGER NOT NULL,
            type TEXT NOT NULL,
            session_load REAL NOT NULL
        )
        """
    )


def insert_workout(date: str, duration_min: int, rpe: int, type_: str, session_load: float) -> int:
    cursor = _conn.execute(
        "INSERT INTO workouts (date, duration_min, rpe, type, session_load) VALUES (?, ?, ?, ?, ?)",
        (date, duration_min, rpe, type_, session_load),
    )
    _conn.commit()
    return cursor.lastrowid


def list_workouts() -> list[dict]:
    cursor = _conn.execute(
        "SELECT id, date, duration_min, rpe, type, session_load FROM workouts ORDER BY date DESC, id DESC"
    )
    return [dict(row) for row in cursor.fetchall()]
