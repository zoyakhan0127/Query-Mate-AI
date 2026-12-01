import re
import sqlite3

from src.Database.connection import get_connection
from validator_integration import check_query_safety


SCOPED_TABLES = {"departments", "students", "teachers", "courses", "enrollments"}


def _install_hod_views(connection, department_id: int):
    """Shadow university tables with department-scoped TEMP views.

    The SQLite authorizer below rejects direct reads from main.*; reads through
    these views are allowed, ensuring row-level isolation even for ad-hoc SQL.
    """
    dept_id = int(department_id)
    statements = {
        "departments": f"SELECT * FROM main.departments WHERE department_id = {dept_id}",
        "students": f"SELECT * FROM main.students WHERE department_id = {dept_id}",
        "teachers": f"SELECT * FROM main.teachers WHERE department_id = {dept_id}",
        "courses": f"SELECT * FROM main.courses WHERE department_id = {dept_id}",
        "enrollments": (
            "SELECT e.* FROM main.enrollments e "
            "WHERE EXISTS (SELECT 1 FROM main.students s "
            f"WHERE s.student_id=e.student_id AND s.department_id={dept_id}) "
            "AND EXISTS (SELECT 1 FROM main.courses c "
            f"WHERE c.course_id=e.course_id AND c.department_id={dept_id})"
        ),
    }
    for table, select_sql in statements.items():
        connection.execute(f'CREATE TEMP VIEW "{table}" AS {select_sql}')


def run_sql_query(query, user_context, approved=False):
    connection = None
    try:
        if not isinstance(query, str) or not query.strip():
            return {"success": False, "error": "Query cannot be empty."}
        sql = query.strip()
        safe, reason = check_query_safety(sql, user_context)

        if not safe:
            if reason.startswith("Requires Approval:"):
                if not approved:
                    return {
                        "success": False,
                        "requires_approval": True,
                        "operation": sql.split()[0].upper(),
                        "error": reason,
                    }
                if user_context.get("role") != "Admin":
                    return {"success": False, "denied": True, "error": "Only Admin can approve writes."}
            else:
                return {"success": False, "denied": True, "error": reason}

        connection = get_connection()
        role = user_context.get("role")
        if role in ("HOD", "Staff") and user_context.get("department_id") is not None:
            department_id = user_context.get("department_id")
            if not isinstance(department_id, int):
                return {"success": False, "denied": True, "error": "HOD department is not configured."}
            _install_hod_views(connection, department_id)

        # SQLite authorizer: read-only for everyone except explicitly approved Admin writes.
        def authorizer(action, arg1, arg2, database, source):
            read_actions = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}
            if action in read_actions:
                if role in ("HOD", "Staff") and user_context.get("department_id") is not None and action == sqlite3.SQLITE_READ:
                    table = (arg1 or "").lower()
                    db_name = (database or "").lower()
                    # Permit base-table reads only when reached through one of the
                    # scoped temp views; reject explicit main.students bypasses.
                    if db_name == "main" and table in SCOPED_TABLES and source not in SCOPED_TABLES:
                        return sqlite3.SQLITE_DENY
                return sqlite3.SQLITE_OK
            if approved and role == "Admin":
                return sqlite3.SQLITE_OK
            return sqlite3.SQLITE_DENY

        connection.set_authorizer(authorizer)
        cursor = connection.execute(sql)
        operation = sql.split()[0].upper()
        if cursor.description:
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchmany(1001)
            truncated = len(rows) > 1000
            rows = rows[:1000]
            return {
                "success": True, "operation": operation, "columns": columns,
                "rows": [dict(zip(columns, row)) for row in rows],
                "rowCount": len(rows), "truncated": truncated,
            }
        connection.commit()
        return {
            "success": True, "operation": operation,
            "message": "SQL operation executed successfully.",
            "affectedRows": connection.total_changes,
        }
    except sqlite3.Error as error:
        if connection:
            connection.rollback()
        return {"success": False, "error": str(error)}
    except Exception as error:
        if connection:
            connection.rollback()
        return {"success": False, "error": str(error)}
    finally:
        if connection:
            connection.close()
