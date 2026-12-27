# RAKHSH (رخش)

Personal, modular, multi-service agent. The deterministic agent core remains separate from the optional conversational language model.

> Current state: early MVP with a Persian chat interface. Neural learning, reinforcement learning, statistical learning, Google integrations, and autonomous feedback learning are not implemented yet.

## Capabilities

- Persian conversational chat through a local Ollama model
- Persistent, session-scoped chat history in SQLite
- Goal intake and rule-based task planning
- Read-only GitHub repository information and recent commits
- Telegram reporting connector (sending requires explicit approval)
- FastAPI API and Persian dashboard with chat and approval queue

## Requirements

- Python 3.11 or newer
- Dependencies in `requirements.txt`
- [Ollama](https://ollama.com/) for local language-model inference

## Setup (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
ollama pull qwen2.5:3b
```

Ollama must be running locally. The default model is `qwen2.5:3b`; change it with `RAKHSH_CHAT_MODEL` if needed.

## Configuration

- `RAKHSH_CHAT_MODEL`: Ollama model name (default: `qwen2.5:3b`)
- `RAKHSH_OLLAMA_URL`: Ollama base URL (default: `http://127.0.0.1:11434`)
- `RAKHSH_CHAT_TIMEOUT`: request timeout in seconds (default: `90`)
- `RAKHSH_DB`: SQLite database path (default: `rakhsh.db`)
- `RAKHSH_HOST`: bind host (default: `127.0.0.1`)
- `RAKHSH_CORS_ORIGINS`: comma-separated trusted browser origins
- `GITHUB_OWNER`, `GITHUB_REPO`, `GITHUB_TOKEN`: optional GitHub configuration
- `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`: optional Telegram configuration

Chat is local by default: prompts are sent to the Ollama service configured above. Do not expose the API publicly; authentication and production security controls are not yet implemented.

## Run

```powershell
python -m uvicorn rakhsh.api.main:app --reload --host 127.0.0.1 --port 8000
```

- Dashboard: http://127.0.0.1:8000/dashboard/
- Chat API: `POST /chat/messages`
- Health: http://127.0.0.1:8000/health
- API docs: http://127.0.0.1:8000/docs

Example chat request:

```json
{
  "session_id": "local-session-001",
  "message": "سلام رخش، خودت را معرفی کن"
}
```

The current chat is conversational only. It does not execute external actions from natural-language messages. Existing goal execution and explicit approval routes remain separate.

## Tests

```bash
pytest -q
```

## Architecture

```text
rakhsh/
  api/             FastAPI application
  conversation/    Local-model conversation engine
  connectors/      GitHub, Telegram, connector interface
  core/            Goal, task, planner, orchestrator
  evaluation/      Run metrics
  memory/           SQLite and conversation history
  security/         Approval policy
dashboard/           Persian dashboard and chat UI
tests/               Automated tests
```

## Next steps

1. Add safe conversation-to-intent routing without automatic external side effects.
2. Connect conversation context to goal planning and task status summaries.
3. Add classical ML and feedback evaluation.
4. Explore neural and reinforcement learning only after reliable task execution and measurable training environments exist.
