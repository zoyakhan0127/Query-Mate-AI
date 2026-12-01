
import json
import re
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from config import get_gemini_client, GEMINI_MODEL
from prompts import SYSTEM_PROMPT
from tools import get_database_schema, run_sql_query, check_university_policy


class AgentState(TypedDict):
    question: str
    schema: str
    sql: str
    query_result: dict
    response: str
    user_context: dict


class QueryMateAgent:

    def __init__(self):
        self.system_prompt = SYSTEM_PROMPT
        self.client = get_gemini_client()

        print("QueryMate AI initialized")
        print("Configuration file model:", GEMINI_MODEL)

        workflow = StateGraph(AgentState)

        workflow.add_node("generate_sql", self.generate_sql)
        workflow.add_node("execute_sql", self.execute_sql)
        workflow.add_node("explain_results", self.explain_results)

        workflow.add_edge(START, "generate_sql")
        workflow.add_edge("generate_sql", "execute_sql")
        workflow.add_edge("execute_sql", "explain_results")
        workflow.add_edge("explain_results", END)

        self.graph = workflow.compile()

    # --------------------------------------------------
    # CHECK WHETHER REQUIRED INFORMATION EXISTS
    # --------------------------------------------------

    @staticmethod
    def get_missing_information(question, schema):

        question_lower = question.lower()

        available_tables = {
            table.lower(): table
            for table in schema.keys()
        }

        all_columns = {}

        for table, details in schema.items():

            columns = set()

            for column in details.get("columns", []):

                if isinstance(column, dict):
                    column_name = column.get("name", "")
                else:
                    column_name = str(column)

                if column_name:
                    columns.add(column_name.lower())

            all_columns[table.lower()] = columns

        # Check whether actual attendance information exists.
        if "attendance" in question_lower:

            attendance_table_exists = any(
                "attendance" in table
                for table in available_tables
            )

            attendance_column_exists = any(
                any("attendance" in column for column in columns)
                for columns in all_columns.values()
            )

            if not attendance_table_exists and not attendance_column_exists:

                return (
                    "attendance information",
                    "The university policy information may be available, "
                    "but the database does not contain an attendance table "
                    "or attendance-related column. Therefore, actual student "
                    "attendance cannot be checked or compared."
                )

        return None

    # --------------------------------------------------
    # GENERATE SQL
    # --------------------------------------------------

    def generate_sql(self, state: AgentState):

        try:

            context = state.get("user_context") or {}

            # Get the actual database schema.
            schema = get_database_schema()

            prompt = f"""
{self.system_prompt}

DATABASE SCHEMA:
{json.dumps(schema, indent=2, default=str)}

USER ROLE: {context.get('role')}
USER DEPARTMENT ID: {context.get('department_id')}

USER QUESTION:
{state['question']}

SQL GENERATION INSTRUCTIONS:

1. Generate exactly one SQLite statement.
2. Use only existing tables and columns shown in the schema.
3. Never invent missing database information.
4. If the requested information is not available in the schema,
   do not generate an unrelated SQL query.
5. For HOD, follow the existing department restrictions.
6. Apply appropriate department restrictions to related tables and joins.
7. Staff can generate SELECT queries only.
8. Admin can generate SELECT, INSERT, UPDATE, or DELETE queries.
   Write operations must follow the existing approval mechanism.
9. Never generate DROP, ALTER, CREATE, PRAGMA, ATTACH, DETACH,
   or multiple SQL statements.
10. Return ONLY the SQL statement.
"""

            response = self.client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )

            sql = (response.text or "").strip()

            if sql.startswith("```"):

                sql = (
                    sql.replace("```sql", "")
                    .replace("```SQL", "")
                    .replace("```", "")
                    .strip()
                )

            return {
                "schema": json.dumps(schema, default=str),
                "sql": sql,
                "query_result": {}
            }

        except Exception as exc:

            return {
                "schema": "",
                "sql": "",
                "query_result": {
                    "success": False,
                    "error": f"SQL generation failed: {exc}"
                }
            }

    # --------------------------------------------------
    # EXECUTE SQL
    # --------------------------------------------------

    def execute_sql(self, state: AgentState):

        try:

            existing = state.get("query_result", {})

            if existing and not existing.get("success", False):
                return {"query_result": existing}

            sql = (state.get("sql") or "").strip()

            if not sql:

                return {
                    "query_result": {
                        "success": False,
                        "error": "No valid SQL query was generated."
                    }
                }

            # Prevent multiple SQL statements.
            if ";" in sql.rstrip(";"):

                return {
                    "query_result": {
                        "success": False,
                        "denied": True,
                        "error": "Multiple SQL statements are not allowed."
                    }
                }

            # Execute through the existing security validator.
            result = run_sql_query(
                sql,
                state.get("user_context") or {}
            )

            return {"query_result": result}

        except Exception as exc:

            return {
                "query_result": {
                    "success": False,
                    "error": f"SQL execution failed: {exc}"
                }
            }

    # --------------------------------------------------
    # EXPLAIN DATABASE RESULTS
    # --------------------------------------------------

    def explain_results(self, state: AgentState):

        result = state.get("query_result") or {}

        if result.get("requires_approval"):

            return {
                "response": (
                    "This operation is waiting for Admin approval. "
                    "It has not been executed yet."
                )
            }

        if not result.get("success"):

            return {
                "response": (
                    "I could not complete your database request. "
                    "Reason: "
                    + result.get("error", "Unknown error")
                )
            }

        try:

            prompt = f"""
{self.system_prompt}

You are explaining an actual database query result.

USER QUESTION:
{state['question']}

SQL QUERY:
{state['sql']}

ACTUAL DATABASE RESULT:
{json.dumps(result, default=str)}

Instructions:

- Answer the exact question asked.
- Use only the actual database result.
- Explain numbers in their correct scope.
- If the result is department-specific, clearly say so.
- If no matching records were found, say that clearly.
- Do not invent records, names, or values.
- Use a natural and helpful response.
- Use a table or bullets only when they improve readability.
- Do not repeat greetings.
- Do not repeat the SQL query in your explanation.
"""

            response = self.client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )

            return {
                "response": (
                    response.text.strip()
                    if response.text
                    else "The query completed successfully."
                )
            }

        except Exception as exc:

            return {
                "response": (
                    "The database query completed, but I could not "
                    f"generate its explanation: {exc}"
                )
            }

    # --------------------------------------------------
    # QUESTION CLASSIFICATION
    # --------------------------------------------------

    @staticmethod
    def classify_question(question: str) -> str:

        text = question.lower().strip()

        policy_terms = (
            "policy", "policies", "rule", "rules",
            "eligibility", "eligible", "penalty",
            "attendance", "requirement", "required percentage",
            "leave policy", "academic regulation",
            "administrative", "guideline", "procedure",
            "examination", "exam", "exam hall",
            "grading criteria", "scholarship criteria",
            "late", "late arrival", "arrives late",
            "minutes late", "late fee", "fee payment",
            "payment deadline", "fine", "fine for",
            "late payment", "payment penalty"
        )

        database_patterns = (
            r"\bshow\b",
            r"\blist\b",
            r"\bfind\b",
            r"\bdisplay\b",
            r"\bretrieve\b",
            r"\bcount\b",
            r"\bhow many\b",
            r"\bgive me\b",
            r"\bwho are\b",
            r"\bwhich students\b",
            r"\bstudent details\b",
            r"\bdatabase records\b",
            r"\bregistered students\b",
            r"\benrolled students\b",
            r"\bcompare\b"
        )

        has_policy = any(
            term in text
            for term in policy_terms
        )

        has_database_request = any(
            re.search(pattern, text)
            for pattern in database_patterns
        )

        asks_individual_eligibility = (
            has_policy
            and re.search(
                r"\b(can|could|is|will|does)\b.+"
                r"\b(sit|attend|qualify|eligible)\b",
                text
            ) is not None
        )

        # Both sources are needed for actual comparisons.
        if has_policy and (
            has_database_request or asks_individual_eligibility
        ):
            return "BOTH"

        if has_policy:
            return "POLICY"

        return "DATABASE"

    # --------------------------------------------------
    # MAIN AGENT
    # --------------------------------------------------

    def run(self, question: str, user_context: dict):

        question_type = self.classify_question(question)

        policy_context = ""

        # Retrieve policy information when required.
        if question_type in ("POLICY", "BOTH"):

            try:

                policy_context = check_university_policy(question)

            except Exception as exc:

                print("Policy retrieval failed:", exc)
                policy_context = ""

        # --------------------------------------------------
        # POLICY-ONLY QUESTIONS
        # --------------------------------------------------

        if question_type == "POLICY":

            if not policy_context or not str(policy_context).strip():

                answer = (
                    "I could not find sufficient information about this "
                    "question in the available university policy documents."
                )

            else:

                try:

                    prompt = f"""
{self.system_prompt}

Answer the user's question using ONLY the retrieved policy information.

USER QUESTION:
{question}

RETRIEVED POLICY INFORMATION:
{policy_context}

Instructions:

- Answer the exact question directly.
- Preserve the original policy meaning.
- Mention the source document and page when available.
- Do not include irrelevant policy information.
- Do not invent a fine, deadline, rule, or penalty.
- If the retrieved passages do not contain the requested information,
  clearly say that it was not found.
- Use a short, natural answer.
"""

                    response = self.client.models.generate_content(
                        model=GEMINI_MODEL,
                        contents=prompt
                    )

                    answer = (
                        response.text.strip()
                        if response.text
                        else (
                            "I could not generate a policy explanation "
                            "from the retrieved information."
                        )
                    )

                except Exception as exc:

                    answer = (
                        "I retrieved policy information, but its explanation "
                        f"is currently unavailable: {exc}"
                    )

            return {
                "answer": answer,
                "sql": "",
                "columns": [],
                "rows": [],
                "rowCount": 0,
                "question_type": "POLICY",
                "operation": "POLICY",
                "requires_approval": False,
                "denied": False,
                "query_result": {
                    "success": True,
                    "policy_context": policy_context
                },
                "policy_context": policy_context
            }

        # --------------------------------------------------
        # CHECK DATABASE SCHEMA BEFORE HYBRID COMPARISON
        # --------------------------------------------------

        if question_type == "BOTH":

            try:

                schema = get_database_schema()

                missing = self.get_missing_information(
                    question,
                    schema
                )

                if missing:

                    missing_name, explanation = missing

                    # Use the retrieved policy and the confirmed
                    # database limitation. Do not generate SQL.
                    prompt = f"""
{self.system_prompt}

USER QUESTION:
{question}

RETRIEVED UNIVERSITY POLICY:
{policy_context}

CONFIRMED DATABASE LIMITATION:
{explanation}

Write one clear, natural answer.

Explain the relevant policy requirement if it is present.
Explain that the required actual database information is missing.
Clearly state that the requested comparison cannot be completed.

Do not identify students.
Do not invent missing values.
Do not claim that a comparison was performed.
Do not repeat the same limitation.
"""

                    try:

                        response = self.client.models.generate_content(
                            model=GEMINI_MODEL,
                            contents=prompt
                        )

                        answer = (
                            response.text.strip()
                            if response.text
                            else explanation
                        )

                    except Exception:

                        answer = explanation

                    return {
                        "answer": answer,
                        "sql": "",
                        "columns": [],
                        "rows": [],
                        "rowCount": 0,
                        "question_type": "BOTH",
                        "operation": "HYBRID",
                        "requires_approval": False,
                        "denied": False,
                        "query_result": {
                            "success": False,
                            "missing_information": missing_name,
                            "error": explanation
                        },
                        "policy_context": policy_context
                    }

            except Exception as exc:

                print("Schema availability check failed:", exc)

        # --------------------------------------------------
        # DATABASE OR HYBRID REQUEST
        # --------------------------------------------------

        try:

            result = self.graph.invoke({
                "question": question,
                "schema": "",
                "sql": "",
                "query_result": {},
                "response": "",
                "user_context": user_context or {}
            })

            query_result = result.get("query_result") or {}
            answer = result.get("response", "")

            # --------------------------------------------------
            # COMBINE DATABASE AND POLICY INFORMATION
            # --------------------------------------------------

            if question_type == "BOTH":

                if not query_result.get("success"):

                    # Do not append large or irrelevant raw policy passages.
                    if policy_context:

                        answer = (
                            answer
                            + "\n\nThe relevant university policy "
                            "information was also retrieved, but the "
                            "database request could not be completed."
                        )

                elif not policy_context:

                    answer = (
                        answer
                        + "\n\nI could not retrieve sufficient information "
                        "from the university policy documents, so I cannot "
                        "complete the policy comparison."
                    )

                else:

                    hybrid_prompt = f"""
{self.system_prompt}

Prepare one clear answer to the user's hybrid question.

USER QUESTION:
{question}

ACTUAL DATABASE RESULT:
{json.dumps(query_result, default=str)}

RETRIEVED UNIVERSITY POLICY:
{policy_context}

Instructions:

- Clearly distinguish actual database facts from policy rules.
- Compare them only when both sources provide sufficient information.
- Explain the conclusion in simple language.
- If either source is insufficient, explain the limitation.
- Do not invent information.
- Do not claim a comparison was completed without sufficient data.
- Avoid repeating the same details.
- Use a natural, helpful response.
"""

                    hybrid_response = self.client.models.generate_content(
                        model=GEMINI_MODEL,
                        contents=hybrid_prompt
                    )

                    if hybrid_response.text:
                        answer = hybrid_response.text.strip()

            return {
                "answer": answer,
                "sql": result.get("sql", ""),
                "columns": query_result.get("columns", []),
                "rows": query_result.get("rows", []),
                "rowCount": query_result.get("rowCount", 0),
                "question_type": question_type,
                "operation": (
                    query_result.get("operation")
                    or (
                        (result.get("sql") or "").split()[:1]
                        or [""]
                    )[0].upper()
                ),
                "requires_approval": bool(
                    query_result.get("requires_approval")
                ),
                "denied": bool(query_result.get("denied")),
                "query_result": query_result,
                "policy_context": policy_context
            }

        except Exception as exc:

            return {
                "answer": (
                    "Sorry, I could not process your request: "
                    f"{exc}"
                ),
                "sql": "",
                "columns": [],
                "rows": [],
                "rowCount": 0,
                "question_type": question_type,
                "operation": "",
                "requires_approval": False,
                "denied": True,
                "query_result": {
                    "success": False,
                    "error": str(exc)
                },
                "policy_context": policy_context
            }

    # --------------------------------------------------
    # AGENT INFORMATION
    # --------------------------------------------------

    def get_agent_info(self):

        return {
            "name": "QueryMate AI",
            "model": GEMINI_MODEL,
            "instructions": self.system_prompt,
            "workflow": [
                "Understand and classify the question",
                "Check database schema when required",
                "Retrieve university policies when required",
                "Generate SQL",
                "Execute SQL through security validation",
                "Explain actual results naturally"
            ]
        }


agent = QueryMateAgent()
