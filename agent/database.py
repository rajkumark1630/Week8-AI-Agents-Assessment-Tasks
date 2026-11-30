
import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone

# Database location
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "agent.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():

    conn = get_connection()
    cursor = conn.cursor()

    # Pending approval actions
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pending_actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL,
            tool_name TEXT NOT NULL,
            action_input TEXT NOT NULL,
            risk_level TEXT NOT NULL,
            status TEXT DEFAULT 'PENDING',
            created_at TEXT NOT NULL,
            resolved_at TEXT,
            result TEXT
        )
    """)

    # Agent audit trail
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agent_steps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            step INTEGER NOT NULL,
            thought TEXT,
            action TEXT,
            action_input TEXT,
            observation TEXT,
            tokens INTEGER DEFAULT 0,
            status TEXT
        )
    """)

    # Usage tracking
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            run_id TEXT NOT NULL,
            tokens_used INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

    print("Database initialized successfully!")


def create_pending_action(run_id, tool_name, action_input):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO pending_actions
        (run_id, tool_name, action_input, risk_level, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        run_id,
        tool_name,
        json.dumps(action_input),
        "SEND_DELETE",
        "PENDING",
        datetime.now(timezone.utc).isoformat()
    ))

    action_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return action_id


def log_agent_step(
    run_id,
    step,
    thought,
    action,
    action_input,
    observation,
    tokens,
    status
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO agent_steps
        (
            run_id, timestamp, step, thought,
            action, action_input, observation,
            tokens, status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        run_id,
        datetime.now(timezone.utc).isoformat(),
        step,
        thought,
        action,
        json.dumps(action_input),
        observation,
        tokens,
        status
    ))

    conn.commit()
    conn.close()


if __name__ == "__main__":
    initialize_database()
