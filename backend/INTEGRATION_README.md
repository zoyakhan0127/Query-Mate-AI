# QueryMate AI — Integrated Frontend + Existing Backend

This package keeps the supplied backend and frontend and connects them. It does not create a replacement database, agent, or RAG store.

## Project layout

- `backend/`: FastAPI app, existing LangGraph agent, SQL tools/security, `university.db`, ChromaDB persistence, and university policy PDFs.
- `frontend/`: original single-page portal, original stylesheet/assets, updated live API integration.

## Setup

### 1. Backend

Open a terminal in `backend/`:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env
```

Open `.env` and set your own `GEMINI_API_KEY`. Do not share or commit `.env`.

Start the API:

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

The API docs are available at `http://127.0.0.1:8000/docs`.

The existing `university.db` and `chroma_db/` are included. The RAG knowledge base does not need to be rebuilt if the supplied ChromaDB files are intact.

### 2. Frontend

Open a second terminal in `frontend/`:

```bash
python -m http.server 5500
```

Open `http://127.0.0.1:5500`.

The frontend calls `http://127.0.0.1:8000` by default. To change this, set `window.QUERYMATE_API_URL` before `js/script.js` loads.

## User IDs used by this integration

The supplied backend has no users table or password authentication. For local integration testing, role is resolved from the user ID:

- Admin: `AD_admin`
- HOD: `HOD_1`, `HOD_2`, or `HOD_3`
- Staff: `ST_1`, `ST_2`, or `ST_3`

Department IDs in the supplied database are:
1. Computer Science
2. Mathematics
3. Business

The password field is retained from the original UI but is not validated by the supplied backend. This role-prefix mechanism is for local coursework/demo use only; it is NOT secure authentication for public deployment. Add real authentication (hashed passwords or an identity provider) before deployment.

## Integration behavior

- `GET /`: API status.
- `GET /api/dashboard?username=...`: live counts from `university.db`.
- `GET /api/tables?username=...`: live table schemas and sample records.
- `GET /api/health?username=...`: existing database health checker (Admin only; global duplicate diagnostics are not exposed to HOD/Staff).
- `POST /ask`: structured agent result (answer, SQL, rows/columns, policy context, approval flags).
- `POST /api/approve`: accepts an approval token, not SQL text. The server executes the exact SQL saved when the pending request was created.

Admin write operations are held for browser approval. HOD and department-assigned Staff are read-only. HOD/Staff department scoping is enforced using SQLite temporary views plus the SQLite authorizer; direct reads from the underlying main tables are denied.

User Management and Activity Logs show an explicit unavailable state because the supplied SQLite database has no users or activity-log table. No fabricated records are displayed.

## Important security limitation

The backend's existing project does not include a password/user identity store. User IDs select a role, so a user can impersonate another role by changing the ID. The Admin approval flow protects the exact pending SQL with a one-time server-side token, but it cannot establish a real person's identity without authentication. Do not expose this demo API to the public internet until authentication and production CORS restrictions are added.
