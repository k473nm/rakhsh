# RAKHSH (رخش)

Personal, modular, multi-service agent. The core is designed to work without an LLM: goal/task models, deterministic planning, connector interfaces, SQLite memory, execution tracking, and explicit approval for external side effects. LLMs may be added later as optional, replaceable helpers.

> Current state: early MVP. Neural learning, reinforcement learning, statistical learning, Google integrations, and autonomous feedback learning are not implemented yet.

## MVP capabilities

- Goal intake and rule-based task planning
- Task execution through a connector registry
- Read-only GitHub repository information and recent commits
- Telegram reporting connector (sending requires explicit approval)
- SQLite persistence for goals, tasks, and key/value memories
- FastAPI endpoints and a small Persian dashboard
- Pending-approval queue and explicit approve/reject endpoint
- Pytest suite and GitHub Actions CI

## Requirements

- Python 3.11 or newer
- Dependencies in `requirements.txt`

## Setup

### Windows (PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Configuration

Set only the integrations you intend to use.

- `GITHUB_OWNER`: GitHub account or organization
- `GITHUB_REPO`: repository name
- `GITHUB_TOKEN`: optional token for private repositories or higher API limits
- `TELEGRAM_BOT_TOKEN`: Telegram bot token
- `TELEGRAM_CHAT_ID`: destination chat ID
- `RAKHSH_DB`: SQLite database path (default: `rakhsh.db`)
- `RAKHSH_HOST`: bind host (default: `127.0.0.1`)
- `RAKHSH_CORS_ORIGINS`: comma-separated trusted browser origins

Do not commit tokens or secrets. Use environment variables or a local, untracked `.env` file loaded by your own development environment.

## Run

```bash
python -m uvicorn rakhsh.api.main:app --reload --host 127.0.0.1 --port 8000
```

- Dashboard: http://127.0.0.1:8000/dashboard/
- Health: http://127.0.0.1:8000/health
- API docs: http://127.0.0.1:8000/docs

## Approval workflow

Sensitive connector actions are not executed automatically. The planner marks them as `pending_approval`.

- List pending actions: `GET /approvals`
- Approve or reject one: `POST /tasks/{task_id}/approve`
- JSON body: `{"approved": true}` or `{"approved": false}`

The current development server binds to localhost by default. It has no user authentication and must not be exposed directly to the public internet. Before remote deployment, add authentication, CSRF protections where applicable, secret management, rate limits, and a production-grade permission model.

## Tests

```bash
pytest -q
```

## Architecture

```text
rakhsh/
  api/          FastAPI application
  connectors/   GitHub, Telegram, connector interface
  core/         Goal, task, planner, orchestrator
  evaluation/   Run metrics
  memory/       SQLite persistence
  security/     Approval policy
dashboard/      Persian web dashboard
tests/          Automated tests
```

## Roadmap

1. Stabilize orchestration, dependencies, persistence, and approval handling.
2. Add integration tests with mocked external APIs.
3. Add structured run history, retry policy, and observability.
4. Add Google Calendar, then Drive and Gmail using official APIs and least-privilege scopes.
5. Add classical ML and feedback evaluation.
6. Explore neural and reinforcement learning only after reliable task execution and measurable training environments exist.
