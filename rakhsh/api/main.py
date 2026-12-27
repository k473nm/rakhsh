"""FastAPI entrypoint for Rakhsh."""
from __future__ import annotations

import os
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from rakhsh.core.goal import Goal
from rakhsh.core.orchestrator import Orchestrator
from rakhsh.memory.store import Store

app = FastAPI(title="Rakhsh", version="0.2.0")

# Keep the development API local by default. Configure additional trusted
# browser origins explicitly through RAKHSH_CORS_ORIGINS when needed.
cors_origins = [
    origin.strip()
    for origin in os.getenv(
        "RAKHSH_CORS_ORIGINS",
        "http://localhost:8000,http://127.0.0.1:8000",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

store = Store()
dashboard_dir = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "dashboard")
)
if os.path.isdir(dashboard_dir):
    app.mount(
        "/dashboard",
        StaticFiles(directory=dashboard_dir, html=True),
        name="dashboard",
    )

orchestrator = Orchestrator(store=store)


class GoalIn(BaseModel):
    title: str
    description: str = ""


class ApprovalIn(BaseModel):
    approved: bool


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": "0.2.0"}


@app.get("/goals")
def list_goals() -> list[dict[str, Any]]:
    return [goal.model_dump() for goal in store.list_goals()]


@app.post("/goals")
async def create_goal(payload: GoalIn) -> dict[str, Any]:
    goal = Goal(title=payload.title, description=payload.description)
    result = await orchestrator.run_goal(goal)
    return result.model_dump()


@app.get("/goals/{goal_id}")
def get_goal(goal_id: int) -> dict[str, Any]:
    goal = store.get_goal(goal_id)
    if goal is None:
        raise HTTPException(status_code=404, detail="goal not found")
    tasks = store.list_tasks(goal_id)
    return {
        "goal": goal.model_dump(),
        "tasks": [task.model_dump() for task in tasks],
    }


@app.get("/approvals")
def list_pending_approvals() -> list[dict[str, Any]]:
    return [task.model_dump() for task in store.list_pending_approvals()]


@app.post("/tasks/{task_id}/approve")
async def decide_task_approval(
    task_id: int,
    payload: ApprovalIn,
) -> dict[str, Any]:
    try:
        task = await orchestrator.approve_task(task_id, payload.approved)
    except ValueError as exc:
        message = str(exc)
        status_code = 404 if message == "task not found" else 409
        raise HTTPException(status_code=status_code, detail=message) from exc
    return task.model_dump()


@app.get("/connectors")
def connectors() -> dict[str, Any]:
    result: dict[str, Any] = {}
    for name, connector in orchestrator.registry.items():
        configured = connector.available()
        if name == "github":
            configured = bool(connector.owner and connector.repo)
        result[name] = {
            "available": connector.available(),
            "configured": configured,
        }
    return result


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "rakhsh.api.main:app",
        host=os.getenv("RAKHSH_HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "8000")),
        reload=True,
    )
