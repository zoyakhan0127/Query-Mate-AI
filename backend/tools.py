from src.Database.database_explorer import get_tables, get_table_schema, get_sample_records
from src.Database.connection import get_connection
from src.Database.query_executor import run_sql_query as execute_query_in_db
from src.RAG.retriever import retrieve_policy_information


def get_database_schema(user_context=None):
    """Return the existing university schema and safe sample records."""
    tables = get_tables()
    database_schema = {}
    context = user_context or {}
    scoped = context.get("role") in ("HOD", "Staff") and context.get("department_id") is not None
    conn = get_connection() if scoped else None
    try:
        for table in tables:
            if scoped:
                dept_id = int(context["department_id"])
                if table == "departments":
                    rows = conn.execute("SELECT * FROM departments WHERE department_id=? LIMIT 3", (dept_id,)).fetchall()
                elif table in ("students", "teachers", "courses"):
                    rows = conn.execute(f'SELECT * FROM "{table}" WHERE department_id=? LIMIT 3', (dept_id,)).fetchall()
                else:
                    rows = conn.execute(
                        "SELECT e.* FROM enrollments e JOIN students s ON s.student_id=e.student_id "
                        "JOIN courses c ON c.course_id=e.course_id "
                        "WHERE s.department_id=? AND c.department_id=? LIMIT 3", (dept_id, dept_id)).fetchall()
                samples = [dict(row) for row in rows]
            else:
                samples = get_sample_records(table, 3)
            database_schema[table] = {
                "columns": get_table_schema(table),
                "sample_records": samples,
            }
    finally:
        if conn:
            conn.close()
    return database_schema


def run_sql_query(query: str, user_context: dict, approved: bool = False):
    """Execute SQL through the existing security validator and SQLite authorizer."""
    return execute_query_in_db(query, user_context, approved=approved)


def check_university_policy(question: str):
    """Retrieve policy passages from the existing ChromaDB knowledge base."""
    return retrieve_policy_information(question)
