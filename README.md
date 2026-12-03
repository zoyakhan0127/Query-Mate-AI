# QueryMate AI
### AI-Powered University Database Management and Query Assistant

QueryMate AI is a web-based intelligent university assistant designed to make university information easier to access and manage. It allows authorized users to interact with university data through a user-friendly website and an AI-powered natural-language query assistant.

Instead of manually searching through database tables or writing SQL queries, users can ask questions in simple language and receive relevant information.

---

## Features

- **AI-Powered Query Assistant:** Ask questions about university data using natural language.
- **Role-Based Access:** Separate dashboards and authorized access for Admin, HOD, and Staff.
- **Database Explorer:** Explore university database tables and records.
- **Database Health Monitoring:** Check database status and integrity.
- **RAG-Based Knowledge Retrieval:** Retrieve relevant information from university policy documents.
- **Secure Authentication:** User authentication and access management.
- **Web-Based Interface:** Access the system through a desktop or laptop browser.

---

## Technologies Used

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, FastAPI |
| Database | SQLite |
| AI Integration | LLM-based query processing |
| Knowledge Retrieval | Retrieval-Augmented Generation (RAG) |
| Vector Database | ChromaDB |
| Version Control | Git and GitHub |

---

## Project Structure

```text
QueryMateAI_Integrated/
│
├── .gitignore
├── README.md
│
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   │
│   ├── main.py
│   ├── agent.py
│   ├── auth.py
│   ├── config.py
│   ├── prompts.py
│   ├── tools.py
│   ├── build_knowledge_base.py
│   ├── validator_integration.py
│   │
│   ├── documents/
│   │   ├── CVU_Academic_Policies.pdf
│   │   └── CVU_Administrative_Policies.pdf
│   │
│   ├── src/
│   │   ├── Database/
│   │   │   ├── connection.py
│   │   │   ├── database_explorer.py
│   │   │   ├── health_checker.py
│   │   │   └── query_executor.py
│   │   │
│   │   └── RAG/
│   │       ├── document_processor.py
│   │       ├── embeddings.py
│   │       ├── retriever.py
│   │       └── vector_store.py
│   │
│   ├── test_rag.py
│   └── test_sec.py
│
└── frontend/
    ├── index.html
    │
    ├── css/
    │   └── style.css
    │
    ├── js/
    │   └── script.js
    │
    └── assets/
        └── logo.svg
```

### Main Components

**Backend**
- `main.py` — Main application entry point and API routes.
- `agent.py` — AI assistant and query-processing logic.
- `auth.py` — Authentication and authorization.
- `config.py` — Application configuration.
- `prompts.py` — Prompts used by the AI assistant.
- `tools.py` — Tools used by the AI agent.
- `build_knowledge_base.py` — Processes documents and builds the knowledge base.
- `validator_integration.py` — Query validation integration.

**Database Module**
- `connection.py` — Database connection management.
- `database_explorer.py` — Database tables and schema exploration.
- `health_checker.py` — Database health checks.
- `query_executor.py` — Query execution.

**RAG Module**
- `document_processor.py` — Processes university documents.
- `embeddings.py` — Generates document embeddings.
- `retriever.py` — Retrieves relevant information.
- `vector_store.py` — Manages vector storage.

**Frontend**
- `index.html` — Website structure.
- `style.css` — Website styling.
- `script.js` — Frontend interactions and backend communication.
- `assets/` — Website images and logos.

---

## Installation and Setup

### 1. Prerequisites

Install the following before running the project:

- Python 3.10 or a compatible version supported by the project dependencies.
- Git.
- A modern web browser.
- Required AI provider credentials, if configured by the project.

### 2. Clone the Repository

Open a terminal and run:

```bash
git clone https://github.com/zoyakhan0127/Query-Mate-AI.git
```

Navigate to the project directory:

```bash
cd Query-Mate-AI
```

### 3. Set Up the Backend

Navigate to the backend folder:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

On macOS/Linux:

```bash
source venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file inside the `backend` folder using the provided example:

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

**macOS/Linux:**

```bash
cp .env.example .env
```

Open the `.env` file and provide the required configuration values, including the AI provider credentials and other settings specified in `.env.example`.

**Important:** Never upload your actual `.env` file, API keys, passwords, or other secret credentials to GitHub.

### 5. Configure the Database

The project uses SQLite for university data storage.

Make sure the required university database file is available at the path expected by the database connection configuration in:

```text
backend/src/Database/connection.py
```

The database file is not included in the public repository. Use the authorized project database or your own compatible database.

### 6. Build the Knowledge Base

The project uses university policy documents for knowledge retrieval.

After configuring the environment and dependencies, run:

```bash
python build_knowledge_base.py
```

Run this command from inside the `backend` folder.

This processes the available documents and prepares the vector knowledge base used by the RAG module.

---

## Running the Project

### Step 1: Start the Backend

Open a terminal in the `backend` directory, activate the virtual environment, and run:

```bash
uvicorn main:app --reload
```

The FastAPI backend will normally be available at:

```text
http://127.0.0.1:8000
```

API documentation (when enabled):

```text
http://127.0.0.1:8000/docs
```

### Step 2: Start the Frontend

Open a second terminal in the main project directory.

Run:

```bash
python -m http.server 5500 --directory frontend
```

Open the website in your browser:

```text
http://127.0.0.1:5500
```

You can also open `frontend/index.html` using VS Code Live Server.

Make sure the backend URL configured in `frontend/js/script.js` points to the running backend.

---

## How to Use QueryMate AI

1. Start the backend and frontend.
2. Open the website in your browser.
3. Log in using an authorized account.
4. The system displays the dashboard according to the user's assigned role.
5. Open the AI Assistant.
6. Enter a question in natural language about the available university information.
7. The AI processes the request and retrieves relevant information.
8. View the response on the website.
9. Use the database explorer and other available dashboard features according to your permissions.

---

## Important Notes

- Backend and frontend must both be running for full website functionality.
- Configure the required environment variables before starting the backend.
- The database must be available at the configured location.
- The knowledge base should be built when setting up the project or when the source documents change.
- Do not commit `.env`, database files, generated vector database files, or Python cache files.
- Only authorized users should access administrative and departmental information.

---

## Troubleshooting

| Problem | Possible Solution |
|---|---|
| Backend does not start | Check Python installation and install dependencies again. |
| Module not found | Activate the virtual environment and run `pip install -r requirements.txt`. |
| Database connection error | Check the database file location and connection configuration. |
| AI assistant does not respond | Verify environment variables and AI provider credentials. |
| Website cannot connect to backend | Check that the backend is running and the API URL in `script.js` is correct. |
| Knowledge retrieval does not work | Check the documents folder and rebuild the knowledge base. |
| Port already in use | Run the application on another available port. |

---

## Project Purpose

QueryMate AI aims to simplify university information management by combining artificial intelligence, database exploration, and document-based knowledge retrieval in one accessible web platform.

It demonstrates how AI can make traditional university database interaction more intuitive, efficient, and user-friendly.

---

**Project:** QueryMate AI  
**Repository:** https://github.com/zoyakhan0127/Query-Mate-AI.git  
**Platform:** Web-Based Application
