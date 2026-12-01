from __future__ import annotations

import secrets
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agent import agent
from auth import get_user_permissions
from src.Database.connection import get_connection
from src.Database.database_explorer import get_tables, get_table_schema, get_sample_records
from src.Database.health_checker import get_db_health
from src.Database.query_executor import run_sql_query

app = FastAPI(title="QueryMate AI API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict to the deployed frontend origin in production.
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pending approvals are short-lived, process-local records. The SQL itself is never
# accepted back from the browser; approval executes the exact stored SQL.
PENDING_APPROVALS: dict[str, dict[str, Any]] = {}
MAX_PENDING = 100


class AskRequest(BaseModel):
    username: str = Field(min_length=1, max_length=120)
    question: str = Field(min_length=1, max_length=4000)
    user_context: dict[str, Any] | None = None


class ApprovalRequest(BaseModel):
    username: str = Field(min_length=1, max_length=120)
    approval_token: str = Field(min_length=20, max_length=200)


def resolve_context(username: str) -> dict[str, Any]:
    context = get_user_permissions(username)
    if context.get("role") == "Guest":
        raise HTTPException(status_code=403, detail="Use an authorized Admin, HOD, or Staff user ID.")
    return {**context, "user_id": username, "approved": False, "pending_sql": None}


@app.get("/")
def home():
    return {"message": "Welcome to QueryMate AI!", "status": "online", "database": "university.db"}


@app.get("/api/dashboard")
def dashboard(username: str):
    context = resolve_context(username)
    conn = get_connection()
    try:
        counts = {}
        for table in ("students", "courses", "teachers", "departments", "enrollments"):
            if context["role"] in ("HOD", "Staff") and context.get("department_id") is not None:
                dept_id = int(context["department_id"])
                if table == "departments":
                    sql, params = "SELECT COUNT(*) FROM departments WHERE department_id = ?", (dept_id,)
                elif table == "students":
                    sql, params = "SELECT COUNT(*) FROM students WHERE department_id = ?", (dept_id,)
                elif table == "teachers":
                    sql, params = "SELECT COUNT(*) FROM teachers WHERE department_id = ?", (dept_id,)
                elif table == "courses":
                    sql, params = "SELECT COUNT(*) FROM courses WHERE department_id = ?", (dept_id,)
                else:
                    sql, params = ("SELECT COUNT(*) FROM enrollments e JOIN students s ON s.student_id=e.student_id "
                                   "JOIN courses c ON c.course_id=e.course_id "
                                   "WHERE s.department_id = ? AND c.department_id = ?", (dept_id, dept_id))
                counts[table] = conn.execute(sql, params).fetchone()[0]
            else:
                counts[table] = conn.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
        return {"counts": counts, "role": context["role"], "department_id": context.get("department_id")}
    finally:
        conn.close()


@app.get("/api/tables")
def tables(username: str, table: str | None = None, limit: int = 5):
    context = resolve_context(username)
    allowed = get_tables()
    if table is not None and table not in allowed:
        raise HTTPException(status_code=404, detail="Table not found.")
    limit = max(1, min(limit, 100))
    selected = [table] if table else allowed
    result = {}
    conn = get_connection()
    try:
        for name in selected:
            if context["role"] in ("HOD", "Staff") and context.get("department_id") is not None:
                dept_id = int(context["department_id"])
                if name == "departments":
                    rows = [dict(r) for r in conn.execute(
                        "SELECT * FROM departments WHERE department_id=? LIMIT ?", (dept_id, limit))]
                elif name in ("students", "teachers", "courses"):
                    rows = [dict(r) for r in conn.execute(
                        f'SELECT * FROM "{name}" WHERE department_id=? LIMIT ?', (dept_id, limit))]
                else:
                    rows = [dict(r) for r in conn.execute(
                        "SELECT e.* FROM enrollments e JOIN students s ON s.student_id=e.student_id "
                        "JOIN courses c ON c.course_id=e.course_id "
                        "WHERE s.department_id=? AND c.department_id=? LIMIT ?", (dept_id, dept_id, limit))]
            else:
                rows = get_sample_records(name, max(1, min(limit, 100)))
            result[name] = {
                "columns": get_table_schema(name),
                "records": rows,
                "record_count": len(rows) if context["role"] == "HOD" else conn.execute(
                    f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
            }
        return {"tables": result, "available_tables": allowed, "role": context["role"]}
    finally:
        conn.close()


@app.get("/api/health")
def health(username: str):
    context = resolve_context(username)
    if context["role"] != "Admin":
        raise HTTPException(status_code=403, detail="Database-wide health diagnostics are restricted to Admin.")
    return get_db_health()


@app.post("/ask")
def ask_question(data: AskRequest):
    context = resolve_context(data.username)
    try:
        # Never trust role/permissions/department sent by the browser.
        result = agent.run(data.question, context)
        query_result = result.get("query_result") or {}
        if query_result.get("requires_approval"):
            if context["role"] != "Admin":
                raise HTTPException(status_code=403, detail="Only Admin can approve write operations.")
            sql = (result.get("sql") or "").strip()
            if not sql or sql.split()[0].upper() not in {"INSERT", "UPDATE", "DELETE"}:
                raise HTTPException(status_code=400, detail="Only INSERT, UPDATE, or DELETE can enter approval.")
            if len(PENDING_APPROVALS) >= MAX_PENDING:
                PENDING_APPROVALS.pop(next(iter(PENDING_APPROVALS)))
            token = secrets.token_urlsafe(32)
            PENDING_APPROVALS[token] = {
                "sql": result.get("sql", ""),
                "username": data.username,
                "role": context["role"],
                "user_context": context,
            }
            result["approval_token"] = token
            result["requires_approval"] = True
        result["question"] = data.question
        result["user_context"] = {
            "role": context["role"],
            "user_id": context["user_id"],
            "department_id": context.get("department_id"),
        }
        return result
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/approve")
def approve_operation(data: ApprovalRequest):
    context = resolve_context(data.username)
    if context["role"] != "Admin":
        raise HTTPException(status_code=403, detail="Only Admin can approve write operations.")
    pending = PENDING_APPROVALS.get(data.approval_token)
    if not pending:
        raise HTTPException(status_code=404, detail="Approval request expired or not found.")
    if pending["username"] != data.username or pending["role"] != "Admin":
        raise HTTPException(status_code=403, detail="This approval request does not belong to this Admin.")
    sql = pending["sql"]
    if not sql or sql.split()[0].upper() not in {"INSERT", "UPDATE", "DELETE"}:
        del PENDING_APPROVALS[data.approval_token]
        raise HTTPException(status_code=400, detail="Pending SQL is not an approved write operation.")
    # Consume the token before execution to prevent replay.
    del PENDING_APPROVALS[data.approval_token]
    context["approved"] = True
    context["pending_sql"] = sql
    result = run_sql_query(sql, context, approved=True)
    return {
        "success": bool(result.get("success")),
        "sql": sql,
        "operation": result.get("operation"),
        "message": result.get("message") or result.get("error"),
        "affectedRows": result.get("affectedRows"),
        "columns": result.get("columns", []),
        "rows": result.get("rows", []),
        "rowCount": result.get("rowCount", 0),
        "denied": not bool(result.get("success")),
    }


@app.get("/agent")
def get_agent_details():
    return agent.get_agent_info()
