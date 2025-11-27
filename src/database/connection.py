"""
Database Connection Manager for Guberna Feedback Digester V2

This module provides a singleton connection manager for SQLite database access.
Uses context manager pattern for transaction management.

Design principles:
- Singleton pattern: Only one connection instance per thread
- Context manager: Automatic commit/rollback on transaction boundaries
- Row factory: Returns rows as dictionaries for easier access
- Thread-safe: Uses thread-local storage
"""

import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Generator


# Thread-local storage for connection instances
_local = threading.local()

# Default database path
DEFAULT_DB_PATH = "data/app.db"


class DatabaseConnection:
    """
    Singleton database connection manager.

    Provides thread-safe access to SQLite database with automatic
    transaction management via context manager.
    """

    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        """
        Initialize database connection.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._connection = None

    def _get_connection(self) -> sqlite3.Connection:
        """
        Get or create database connection.

        Returns:
            SQLite connection object with row factory configured
        """
        if self._connection is None:
            # Ensure database file exists
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

            # Create connection
            self._connection = sqlite3.connect(self.db_path)

            # Enable foreign key constraints
            self._connection.execute("PRAGMA foreign_keys = ON;")

            # Set row factory to return dicts instead of tuples
            self._connection.row_factory = sqlite3.Row

        return self._connection

    def close(self):
        """Close the database connection if it exists."""
        if self._connection:
            self._connection.close()
            self._connection = None

    @property
    def connection(self) -> sqlite3.Connection:
        """Get the active database connection."""
        return self._get_connection()


def get_db_connection() -> DatabaseConnection:
    """
    Get thread-local singleton database connection instance.

    Returns:
        DatabaseConnection instance for current thread

    Example:
        >>> conn = get_db_connection()
        >>> cursor = conn.connection.cursor()
        >>> cursor.execute("SELECT * FROM forms")
        >>> rows = cursor.fetchall()
    """
    if not hasattr(_local, 'db_connection'):
        _local.db_connection = DatabaseConnection()
    return _local.db_connection


@contextmanager
def db_transaction() -> Generator[sqlite3.Connection, None, None]:
    """
    Context manager for database transactions.

    Automatically commits on success, rolls back on exception.
    Ensures connection is properly managed.

    Yields:
        SQLite connection object

    Example:
        >>> with db_transaction() as conn:
        ...     cursor = conn.cursor()
        ...     cursor.execute("INSERT INTO forms (filename) VALUES (?)", ("test.xlsx",))
        ...     # Automatically commits on exit
        ...
        >>> # Or with error handling:
        >>> try:
        ...     with db_transaction() as conn:
        ...         cursor = conn.cursor()
        ...         cursor.execute("INSERT ...")
        ... except sqlite3.Error as e:
        ...     print(f"Transaction failed: {e}")
        ...     # Automatically rolled back
    """
    db_conn = get_db_connection()
    conn = db_conn.connection

    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e


def execute_query(query: str, params: tuple = None) -> list:
    """
    Execute a SELECT query and return all results as list of dicts.

    Args:
        query: SQL SELECT statement
        params: Query parameters (optional)

    Returns:
        List of dictionaries (one per row)

    Example:
        >>> results = execute_query(
        ...     "SELECT * FROM forms WHERE id = ?",
        ...     (1,)
        ... )
        >>> for row in results:
        ...     print(row['filename'])
    """
    conn = get_db_connection().connection
    cursor = conn.cursor()

    if params:
        cursor.execute(query, params)
    else:
        cursor.execute(query)

    # Convert Row objects to dictionaries
    rows = cursor.fetchall()
    return [dict(row) for row in rows]


def execute_insert(query: str, params: tuple) -> int:
    """
    Execute an INSERT statement and return the last inserted row ID.

    Args:
        query: SQL INSERT statement
        params: Query parameters

    Returns:
        Last inserted row ID

    Raises:
        sqlite3.Error: If insert fails

    Example:
        >>> form_id = execute_insert(
        ...     "INSERT INTO forms (filename, event_name) VALUES (?, ?)",
        ...     ("test.xlsx", "Test Event")
        ... )
        >>> print(f"Inserted form with ID: {form_id}")
    """
    with db_transaction() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        return cursor.lastrowid


def execute_update(query: str, params: tuple) -> int:
    """
    Execute an UPDATE or DELETE statement and return number of affected rows.

    Args:
        query: SQL UPDATE or DELETE statement
        params: Query parameters

    Returns:
        Number of rows affected

    Example:
        >>> affected = execute_update(
        ...     "UPDATE questions SET display_name = ? WHERE id = ?",
        ...     ("New Name", 1)
        ... )
        >>> print(f"Updated {affected} rows")
    """
    with db_transaction() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        return cursor.rowcount


def close_all_connections():
    """
    Close all database connections.

    Call this when shutting down the application.
    """
    if hasattr(_local, 'db_connection'):
        _local.db_connection.close()
        del _local.db_connection


if __name__ == "__main__":
    # Test connection
    print("Testing database connection...")

    try:
        conn = get_db_connection()
        print(f"✓ Connected to: {conn.db_path}")

        # Test query
        cursor = conn.connection.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()

        print(f"\nTables in database:")
        for table in tables:
            print(f"  - {table['name']}")

        close_all_connections()
        print("\n✓ Connection closed successfully")

    except Exception as e:
        print(f"✗ Connection test failed: {e}")
