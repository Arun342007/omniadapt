import sqlite3
from pathlib import Path

# The database is one file, saved in the project folder.
DB_PATH = Path(__file__).resolve().parent.parent / "omniadapt.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us read columns by name
    return conn

def init_db():
    """Create the answers table and add any missing columns."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                lesson_id INTEGER NOT NULL,
                is_correct INTEGER NOT NULL,
                time_taken_seconds REAL NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # Older databases don't have client_id yet, so add it if it's missing
        columns = [row["name"] for row in conn.execute("PRAGMA table_info(answers)")]
        if "client_id" not in columns:
            conn.execute("ALTER TABLE answers ADD COLUMN client_id TEXT")
        # A UNIQUE index means two rows can't share the same client_id
        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_answers_client_id
            ON answers(client_id)
        """)