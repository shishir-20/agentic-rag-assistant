# memory/persistent_memory.py

import sqlite3
import os

# Always resolve path relative to this file's location
_HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(_HERE, "chat_memory.db")


def init_memory():
    """Create memory table if not exists."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            role      TEXT    NOT NULL,
            message   TEXT    NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()
    print(f"[memory] ✅ Persistent memory DB ready at {DB_PATH}")


def save_message(role: str, message: str):
    """Save a single user or assistant message."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO conversations (role, message) VALUES (?, ?)",
            (role, message)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"[memory] Save failed: {e}")


def get_recent_context(limit: int = 10) -> str:
    """
    Fetch the most recent N messages and return as formatted string.
    Returns empty string if no history.
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT role, message
            FROM conversations
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return ""

        rows.reverse()  # oldest first
        context = "\n".join([
            f"{role.capitalize()}: {message[:300]}"
            for role, message in rows
        ])
        return context

    except Exception as e:
        print(f"[memory] Read failed: {e}")
        return ""


def clear_memory():
    """Delete all conversation history."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM conversations")
        conn.commit()
        conn.close()
        print("[memory] ✅ Memory cleared.")
    except Exception as e:
        print(f"[memory] Clear failed: {e}")