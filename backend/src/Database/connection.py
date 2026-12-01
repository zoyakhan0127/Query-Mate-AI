import sqlite3
from pathlib import Path

# Get the main project folder
BASE_DIR = Path(__file__).resolve().parents[2]

# Database file path
DB_PATH = BASE_DIR / "university.db"


def get_connection():
    """Connect to the university database."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def test_connection():
    """Check whether the database connection works."""
    try:
        connection = get_connection()
        connection.execute("SELECT 1")
        connection.close()

        return True

    except sqlite3.Error:
        return False