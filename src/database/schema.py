"""
Database Schema Definition for Guberna Feedback Digester V2

This module defines the complete SQLite schema with 5 tables:
- forms: Store uploaded form metadata
- questions: Store questions with detected types
- speakers: Store speaker names (many-to-many)
- responses: Store raw response data as JSON
- question_matches: Store matched questions for comparison

Design principles:
- JSON storage for raw responses (preserves original data)
- Soft deletes (is_excluded flag)
- Normalized design with proper foreign keys
- Indexes for common query patterns
"""

import sqlite3
from pathlib import Path


# SQL statements for table creation
CREATE_FORMS_TABLE = """
CREATE TABLE IF NOT EXISTS forms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    event_name TEXT,
    event_date DATE,
    course_type TEXT,
    course_language TEXT,
    total_responses INTEGER DEFAULT 0,
    total_questions INTEGER DEFAULT 0,
    is_deleted BOOLEAN DEFAULT FALSE,
    UNIQUE(filename, upload_date)
);
"""

CREATE_FORMS_INDEXES = """
CREATE INDEX IF NOT EXISTS idx_forms_event_name ON forms(event_name);
CREATE INDEX IF NOT EXISTS idx_forms_upload_date ON forms(upload_date DESC);
"""

CREATE_QUESTIONS_TABLE = """
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    form_id INTEGER NOT NULL REFERENCES forms(id) ON DELETE CASCADE,
    original_text TEXT NOT NULL,
    display_name TEXT,
    session_title TEXT,
    question_type TEXT NOT NULL,
    question_subtype TEXT,
    column_index INTEGER NOT NULL,
    has_speakers BOOLEAN DEFAULT FALSE,
    detection_confidence FLOAT DEFAULT 1.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(form_id, original_text)
);
"""

CREATE_QUESTIONS_INDEXES = """
CREATE INDEX IF NOT EXISTS idx_questions_form_id ON questions(form_id);
CREATE INDEX IF NOT EXISTS idx_questions_type ON questions(question_type);
CREATE INDEX IF NOT EXISTS idx_questions_display_name ON questions(display_name);
"""

CREATE_SPEAKERS_TABLE = """
CREATE TABLE IF NOT EXISTS speakers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    speaker_name TEXT NOT NULL,
    speaker_order INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(question_id, speaker_name)
);
"""

CREATE_SPEAKERS_INDEXES = """
CREATE INDEX IF NOT EXISTS idx_speakers_question_id ON speakers(question_id);
CREATE INDEX IF NOT EXISTS idx_speakers_name ON speakers(speaker_name);
"""

CREATE_RESPONSES_TABLE = """
CREATE TABLE IF NOT EXISTS responses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    form_id INTEGER NOT NULL REFERENCES forms(id) ON DELETE CASCADE,
    response_index INTEGER NOT NULL,
    raw_data TEXT NOT NULL,
    is_excluded BOOLEAN DEFAULT FALSE,
    exclusion_reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(form_id, response_index)
);
"""

CREATE_RESPONSES_INDEXES = """
CREATE INDEX IF NOT EXISTS idx_responses_form_id ON responses(form_id);
CREATE INDEX IF NOT EXISTS idx_responses_excluded ON responses(is_excluded);
"""

CREATE_QUESTION_MATCHES_TABLE = """
CREATE TABLE IF NOT EXISTS question_matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question_id_1 INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    question_id_2 INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    match_method TEXT DEFAULT 'exact',
    confidence FLOAT DEFAULT 1.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(question_id_1, question_id_2),
    CHECK(question_id_1 < question_id_2)
);
"""

CREATE_QUESTION_MATCHES_INDEXES = """
CREATE INDEX IF NOT EXISTS idx_question_matches_q1 ON question_matches(question_id_1);
CREATE INDEX IF NOT EXISTS idx_question_matches_q2 ON question_matches(question_id_2);
"""


def initialize_database(db_path: str = "data/app.db") -> None:
    """
    Initialize the database with all tables and indexes.

    Creates the database file if it doesn't exist and sets up all tables.
    Safe to run multiple times (uses IF NOT EXISTS).

    Args:
        db_path: Path to SQLite database file (default: data/app.db)

    Raises:
        sqlite3.Error: If database initialization fails
    """
    try:
        # Ensure parent directory exists
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        # Connect to database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Enable foreign key constraints
        cursor.execute("PRAGMA foreign_keys = ON;")

        # Create tables
        cursor.executescript(CREATE_FORMS_TABLE)
        cursor.executescript(CREATE_FORMS_INDEXES)

        cursor.executescript(CREATE_QUESTIONS_TABLE)
        cursor.executescript(CREATE_QUESTIONS_INDEXES)

        cursor.executescript(CREATE_SPEAKERS_TABLE)
        cursor.executescript(CREATE_SPEAKERS_INDEXES)

        cursor.executescript(CREATE_RESPONSES_TABLE)
        cursor.executescript(CREATE_RESPONSES_INDEXES)

        cursor.executescript(CREATE_QUESTION_MATCHES_TABLE)
        cursor.executescript(CREATE_QUESTION_MATCHES_INDEXES)

        # Commit changes
        conn.commit()
        conn.close()

        print(f"Database initialized successfully at: {db_path}")

    except sqlite3.Error as e:
        print(f"Database initialization failed: {e}")
        raise


def drop_all_tables(db_path: str = "data/app.db") -> None:
    """
    Drop all tables from the database. USE WITH CAUTION!

    This is primarily for development/testing. Never call this in production.

    Args:
        db_path: Path to SQLite database file
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Drop tables in reverse order (respecting foreign keys)
    cursor.execute("DROP TABLE IF EXISTS question_matches;")
    cursor.execute("DROP TABLE IF EXISTS responses;")
    cursor.execute("DROP TABLE IF EXISTS speakers;")
    cursor.execute("DROP TABLE IF EXISTS questions;")
    cursor.execute("DROP TABLE IF EXISTS forms;")

    conn.commit()
    conn.close()

    print(f"All tables dropped from: {db_path}")


def verify_schema(db_path: str = "data/app.db") -> dict:
    """
    Verify that all tables exist and return schema information.

    Args:
        db_path: Path to SQLite database file

    Returns:
        Dictionary with table names as keys and True/False as values
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    expected_tables = [
        'forms',
        'questions',
        'speakers',
        'responses',
        'question_matches'
    ]

    result = {}
    for table in expected_tables:
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?;",
            (table,)
        )
        result[table] = cursor.fetchone() is not None

    conn.close()
    return result


if __name__ == "__main__":
    # Initialize database when run directly
    initialize_database()

    # Verify schema
    schema_status = verify_schema()
    print("\nSchema verification:")
    for table, exists in schema_status.items():
        status = "✓" if exists else "✗"
        print(f"  {status} {table}")
