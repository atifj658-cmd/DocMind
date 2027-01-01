
import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).parent / "docmind.db"


def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_db_connection()

    # Documents table
    connection.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id TEXT PRIMARY KEY,
            original_name TEXT NOT NULL,
            stored_name TEXT NOT NULL,
            size INTEGER NOT NULL,
            extension TEXT NOT NULL,
            uploaded_at TEXT NOT NULL,
            extracted_text TEXT
        )
    """)

    # Existing database mein extracted_text column add karna
    try:
        connection.execute(
            "ALTER TABLE documents ADD COLUMN extracted_text TEXT"
        )
        connection.commit()

    except sqlite3.OperationalError:
        pass

    # Users table
    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()
