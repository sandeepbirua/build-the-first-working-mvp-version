# DevPilot AI

DevPilot AI is an enterprise-style AI developer copilot MVP for scanning projects, understanding Jira stories, reading database schemas, assisting with SQL, analyzing code impact, generating test plans, previewing patches, and applying changes only after human approval.

## What Works In This MVP

- Project scanning from a local path with language/framework detection, architecture layers, entry points, and dependency hints.
- Jira story paste analyzer with requirements, acceptance criteria, edge cases, developer notes, and Jira comment draft.
- Business capability summary that combines project scan, Jira analysis, and database schema.
- Database schema reader for pasted DDL and SQLite files, plus safe connection config validation for SQL Server, PostgreSQL, and MySQL.
- SQL assistant that generates SELECT-only query drafts, explains SQL, suggests optimizations, and blocks destructive execution.
- Code impact, refactoring, and testing intelligence agents with confidence scoring and coverage/test scenario suggestions.
- Patch suggestion workflow with unified diff preview, approve/reject/edit states, change history, and file writes only after approval.
- React UI with dashboard, scanner, Jira analyzer, architecture viewer, database explorer, SQL assistant, testing pages, patch review, Jira comment draft, agent chat, and dark/light mode.

## Repository Layout

```text
backend/
  app/
    main.py
    core/
    api/
    agents/
    tools/
    schemas/
    services/
    storage/
    prompts/
frontend/
  src/
    pages/
    components/
    services/
    hooks/
    layouts/
```

## Setup

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## Sample Project Scan Flow

1. Open Project Scanner.
2. Paste a local project path, for example `C:\repos\my-api`.
3. Click Scan Project.
4. Review detected languages, framework hints, architecture layers, entry points, dependency flow, and code-to-database references.

## Sample Jira Story Analysis Flow

1. Open Jira Story Analyzer.
2. Paste a Jira story with business description and acceptance criteria.
3. Click Analyze Story.
4. Review extracted requirements, impacted modules, edge cases, test cases, developer notes, and the generated Jira comment draft.

## Sample Database Schema Analysis Flow

1. Open Database Explorer.
2. Paste SQL DDL or provide a SQLite database path.
3. Click Read Schema.
4. Ask SQL questions in SQL Assistant.
5. Generated SELECT queries are previewed and require approval before execution. Destructive SQL is never run directly.

## Safety Rules

- Secrets are redacted before logging or returning responses.
- Patch writes require explicit approval.
- SQL execution is blocked unless approved, and destructive statements require stronger confirmation.
- Configuration belongs in `.env`, not source code.

## Next Production Steps

- Add LangGraph state machines around each agent.
- Add ChromaDB/FAISS embeddings for semantic code search.
- Add Jira OAuth/API posting with approval.
- Add real database drivers behind the existing connector interface.
- Add authentication, RBAC, audit exports, and persistent storage.
