import re

WRITE_OPERATIONS = {"INSERT", "UPDATE", "DELETE"}


def check_query_safety(query: str, user_context: dict):
    """Validate one SQL statement against role policy before execution."""
    if not isinstance(query, str) or not query.strip():
        return False, "Query is empty."
    sql = query.strip()
    if ";" in sql.rstrip(";"):
        return False, "Security Alert: Multiple SQL statements are not allowed."
    role = user_context.get("role", "Guest")
    operation_match = re.match(r"^\s*([A-Za-z]+)", sql)
    operation = operation_match.group(1).upper() if operation_match else ""
    if role == "Guest":
        return False, "Security Alert: Guests are not authorized."
    if operation in WRITE_OPERATIONS:
        if role != "Admin":
            return False, f"Security Alert: {role} is read-only and cannot perform {operation}."
        return False, f"Requires Approval: {operation} operation detected."
    if operation not in {"SELECT", "WITH", "EXPLAIN"}:
        return False, "Security Alert: This SQL operation is not permitted."
    if role == "HOD":
        dept_id = user_context.get("department_id")
        if not isinstance(dept_id, int):
            return False, "Security Alert: HOD department is not configured."
        # Row-level isolation is enforced in query_executor with department-scoped
        # TEMP views and SQLite's authorizer, not by trusting SQL text filters.
    return True, "Query is safe (Read-Only)."


def human_approval(query: str):
    """Deprecated terminal approval; browser approval is handled by FastAPI."""
    return False
