"""
Database module for QuickNotes.
Handles SQLite connection and initialization.
"""
import sqlite3
import os
from contextlib import contextmanager

# Database file path - uses environment variable or defaults to instance folder
DATABASE_PATH = os.environ.get('DATABASE_PATH', 'instance/notes.db')


def get_db_connection():
    """
    Create a database connection with row factory for dict-like access.
    In production, consider using connection pooling.
    """
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # Allows accessing columns by name
    return conn


@contextmanager
def get_db():
    """
    Context manager for database connections.
    Ensures connections are properly closed even if errors occur.
    Usage:
        with get_db() as conn:
            cursor = conn.execute('SELECT * FROM notes')
            notes = cursor.fetchall()
    """
    conn = get_db_connection()
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    """
    Initialize the database schema.
    Creates the notes table if it doesn't exist.
    This is idempotent - safe to run multiple times.
    """
    # Ensure the instance directory exists
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)

    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # Create index for faster search queries
        conn.execute('''
            CREATE INDEX IF NOT EXISTS idx_notes_search
            ON notes(title, content)
        ''')
        conn.commit()
        print("Database initialized successfully")


def drop_db():
    """Drop all tables - useful for testing."""
    with get_db() as conn:
        conn.execute('DROP TABLE IF EXISTS notes')
        conn.commit()
        print("Database dropped")


if __name__ == '__main__':
    init_db()