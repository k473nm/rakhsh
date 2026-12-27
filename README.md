# RAKHSH (رخش)

Personal, modular, multi-service AI agent. LLM-free core: goal/task management, planning, memory (SQLite), connectors, evaluation, security gate. LLMs are optional swappable helpers.

## Phase 1 (MVP)
- Goal intake + planning (rule-based)
- GitHub read-only connector
- Telegram reporting connector
- SQLite memory
- FastAPI + dashboard
- Tests

## Run
```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn rakhsh.api.main:app --reload --port 8000
```
Open http://localhost:8000/dashboard/

## Test
```bash
.venv/bin/pytest -q
```

## Env
- GITHUB_TOKEN (optional, for private repos)
- GITHUB_OWNER, GITHUB_REPO
- TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
- RAKHSH_DB (default rakhsh.db)