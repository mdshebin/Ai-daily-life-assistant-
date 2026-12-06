"""
database.py
-----------
All SQLite work lives here: creating the tables and reading/writing
tasks and notes. Keeping it separate keeps app.py easy to read.
"""

import sqlite3
from contextlib import closing
from pathlib import Path

# The database file is created next to this file, inside a "data" folder.
DB_PATH = Path(__file__).resolve().parent / "data" / "assistant.db"

PRIORITIES = ["High", "Medium", "Low"]
NOTE_TAGS = ["Personal", "Work", "Idea", "Health", "Learning"]


def get_connection():
    """Open a connection to the SQLite database."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us use row["title"] instead of row[0]
    return conn


def init_db():
    """Create the tables the first time the app runs."""
    with closing(get_connection()) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                title      TEXT NOT NULL,
                priority   TEXT NOT NULL DEFAULT 'Medium',
                due_date   TEXT,
                due_time   TEXT,
                done       INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS notes (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                title      TEXT NOT NULL,
                content    TEXT NOT NULL,
                tag        TEXT NOT NULL DEFAULT 'Personal',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        conn.commit()


# ---------------------------------------------------------------- small helpers
def _fetch_all(query, params=()):
    with closing(get_connection()) as conn:
        return conn.execute(query, params).fetchall()


def _execute(query, params=()):
    with closing(get_connection()) as conn:
        cursor = conn.execute(query, params)
        conn.commit()
        return cursor.lastrowid


# ---------------------------------------------------------------- tasks
def add_task(title, priority="Medium", due_date="", due_time=""):
    """Insert a new task and return its id."""
    return _execute(
        "INSERT INTO tasks (title, priority, due_date, due_time) VALUES (?, ?, ?, ?)",
        (title.strip(), priority, due_date or "", due_time or ""),
    )


def get_tasks(status="all", due_date=None):
    """
    Return tasks as rows.

    status: "all", "pending" or "completed"
    due_date: optional "YYYY-MM-DD" filter
    """
    query = "SELECT * FROM tasks"
    conditions = []
    params = []

    if status == "pending":
        conditions.append("done = 0")
    elif status == "completed":
        conditions.append("done = 1")

    if due_date:
        conditions.append("due_date = ?")
        params.append(due_date)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    # Open tasks first, then high priority, then earliest time.
    query += """
        ORDER BY done ASC,
                 CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END,
                 due_time = '' ASC,
                 due_time ASC,
                 id DESC
    """
    return _fetch_all(query, params)


def toggle_task(task_id):
    """Flip a task between done and not done."""
    _execute("UPDATE tasks SET done = 1 - done WHERE id = ?", (task_id,))


def delete_task(task_id):
    _execute("DELETE FROM tasks WHERE id = ?", (task_id,))


# ---------------------------------------------------------------- notes
def add_note(title, content, tag="Personal"):
    """Insert a new note and return its id."""
    return _execute(
        "INSERT INTO notes (title, content, tag) VALUES (?, ?, ?)",
        (title.strip() or "Untitled", content.strip(), tag),
    )


def get_notes(search=""):
    """Return notes, newest first, optionally filtered by a search word."""
    if search.strip():
        term = f"%{search.strip()}%"
        return _fetch_all(
            """
            SELECT * FROM notes
            WHERE title LIKE ? OR content LIKE ? OR tag LIKE ?
            ORDER BY id DESC
            """,
            (term, term, term),
        )
    return _fetch_all("SELECT * FROM notes ORDER BY id DESC")


def delete_note(note_id):
    _execute("DELETE FROM notes WHERE id = ?", (note_id,))
