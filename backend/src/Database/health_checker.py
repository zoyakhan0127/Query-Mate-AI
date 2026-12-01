
import sqlite3
from pathlib import Path

from src.Database.connection import get_connection, DB_PATH
from src.Database.database_explorer import get_tables


def get_db_health():
    """Check database health and return a health report."""

    report = {
        "database_size": 0,
        "total_tables": 0,
        "total_records": 0,
        "duplicates": [],
        "tables_without_indexes": [],
        "active_issues": [],
        "status": "GOOD"
    }

    try:
        connection = get_connection()

        # Database size
        if Path(DB_PATH).exists():
            report["database_size"] = Path(DB_PATH).stat().st_size

        tables = get_tables()
        report["total_tables"] = len(tables)

        for table in tables:

            # Count records
            count = connection.execute(
                f'SELECT COUNT(*) FROM "{table}"'
            ).fetchone()[0]

            report["total_records"] += count

            # Check indexes
            indexes = connection.execute(
                f'PRAGMA index_list("{table}")'
            ).fetchall()

            if not indexes:
                report["tables_without_indexes"].append(table)

            # Check duplicate values in common unique columns
            columns = connection.execute(
                f'PRAGMA table_info("{table}")'
            ).fetchall()

            for column in columns:
                column_name = column["name"]

                if column_name in (
                    "roll_number", "email", "course_code"
                ):
                    duplicates = connection.execute(
                        f'''
                        SELECT "{column_name}", COUNT(*)
                        FROM "{table}"
                        WHERE "{column_name}" IS NOT NULL
                        GROUP BY "{column_name}"
                        HAVING COUNT(*) > 1
                        '''
                    ).fetchall()

                    for duplicate in duplicates:
                        issue = {
                            "table": table,
                            "column": column_name,
                            "value": duplicate[0],
                            "count": duplicate[1]
                        }
                        report["duplicates"].append(issue)

        connection.close()

        # Create issue descriptions
        if report["duplicates"]:
            report["active_issues"].append(
                "Duplicate values found."
            )

        if report["tables_without_indexes"]:
            report["active_issues"].append(
                "Some tables have no indexes."
            )

        if report["active_issues"]:
            report["status"] = "WARNING"

        return report

    except Exception as error:
        report["status"] = "CRITICAL"
        report["active_issues"].append(str(error))
        return report
