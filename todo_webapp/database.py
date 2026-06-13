"""
================================================================
 database.py — SQLite-Datenzugriffsschicht
================================================================
 Kapselt sämtliche Datenbankoperationen für Benutzer und Tasks.
 Verwendet reines sqlite3 (Standardbibliothek) — keine ORM-
 Abhängigkeiten nötig.

 Tabellen:
   user(id, username, password_hash)
   task(id, user_id, title, status, created_at)
================================================================
"""

import os
import sqlite3
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "app.db")


def get_connection() -> sqlite3.Connection:
    """Öffnet eine neue Verbindung mit Zeilen als Dict-ähnliche Objekte."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    """Erstellt die benötigten Tabellen, falls sie noch nicht existieren."""
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS task (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'open',
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES user (id) ON DELETE CASCADE
        )
    """)
    conn.commit()
    conn.close()


# ----------------------------------------------------------------
# BENUTZER
# ----------------------------------------------------------------
def get_user_by_username(username: str):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM user WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    return row


def get_user_by_id(user_id: int):
    if user_id is None:
        return None
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM user WHERE id = ?", (user_id,)
    ).fetchone()
    conn.close()
    return row


def create_user(username: str, password_hash: str) -> int:
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO user (username, password_hash) VALUES (?, ?)",
        (username, password_hash),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


# ----------------------------------------------------------------
# TASKS
# ----------------------------------------------------------------
def _row_to_task_dict(row: sqlite3.Row) -> dict:
    """Wandelt eine DB-Zeile in das JSON-Format für das Frontend um."""
    created = datetime.fromisoformat(row["created_at"])
    return {
        "id": row["id"],
        "title": row["title"],
        "status": row["status"],
        "created_at": created.strftime("%d.%m.%Y %H:%M"),
    }


def get_tasks(user_id: int) -> list:
    """Gibt alle Tasks eines Benutzers zurück (neueste zuerst)."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM task WHERE user_id = ? ORDER BY id DESC", (user_id,)
    ).fetchall()
    conn.close()
    return [_row_to_task_dict(r) for r in rows]


def create_task(user_id: int, title: str) -> dict:
    conn = get_connection()
    created_at = datetime.utcnow().isoformat()
    cur = conn.execute(
        "INSERT INTO task (user_id, title, status, created_at) VALUES (?, ?, 'open', ?)",
        (user_id, title, created_at),
    )
    conn.commit()
    new_id = cur.lastrowid
    row = conn.execute("SELECT * FROM task WHERE id = ?", (new_id,)).fetchone()
    conn.close()
    return _row_to_task_dict(row)


def task_belongs_to_user(task_id: int, user_id: int) -> bool:
    conn = get_connection()
    row = conn.execute(
        "SELECT id FROM task WHERE id = ? AND user_id = ?", (task_id, user_id)
    ).fetchone()
    conn.close()
    return row is not None


def update_task(task_id: int, status: str = None, title: str = None) -> dict:
    conn = get_connection()
    if status is not None:
        conn.execute("UPDATE task SET status = ? WHERE id = ?", (status, task_id))
    if title is not None:
        conn.execute("UPDATE task SET title = ? WHERE id = ?", (title, task_id))
    conn.commit()
    row = conn.execute("SELECT * FROM task WHERE id = ?", (task_id,)).fetchone()
    conn.close()
    return _row_to_task_dict(row)


def delete_task(task_id: int) -> None:
    conn = get_connection()
    conn.execute("DELETE FROM task WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
