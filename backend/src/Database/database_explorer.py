
from src.Database.connection import get_connection


def get_tables():
    """Return all user-created tables."""
    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)

        return [row["name"] for row in cursor.fetchall()]

    finally:
        connection.close()


def get_table_schema(table_name):
    """Return column information for a table."""
    tables = get_tables()

    if table_name not in tables:
        raise ValueError("Table does not exist.")

    connection = get_connection()

    try:
        cursor = connection.execute(
            f'PRAGMA table_info("{table_name}")'
        )

        columns = cursor.fetchall()

        return [
            {
                "name": row["name"],
                "type": row["type"],
                "notNull": bool(row["notnull"]),
                "defaultValue": row["dflt_value"],
                "primaryKey": bool(row["pk"])
            }
            for row in columns
        ]

    finally:
        connection.close()


def get_sample_records(table_name, limit=5):
    """Return sample records from a table."""

    tables = get_tables()

    if table_name not in tables:
        raise ValueError("Table does not exist.")

    if not isinstance(limit, int) or not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")

    connection = get_connection()

    try:
        cursor = connection.execute(
            f'SELECT * FROM "{table_name}" LIMIT ?',
            (limit,)
        )

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()
