"""FastAPI entrypoint for Rakhsh."""
from __future__ import annotations

import os
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
import os
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from rakhsh.core.goal import Goal
from rakhsh.core.orchestrator import Orchestrator
from rakhsh.memory.store import Store

app = FastAPI(title="Rakhsh", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

store = Store()

_DASH = os.path.join(os.path.dirname(__file__), "..", "..", "dashboard")
if os.path.isdir(_DASH):
    app.mount("/dashboard", StaticFiles(directory=_DASH, html=True), name="dashboard")
orch = Orchestrator(store=store)


class GoalIn(BaseModel):
    title: str
    description: str = ""


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/goals")
def list_goals() -> list[dict[str, Any]]:
    return [g.model_dump() for g in store.list_goals()]


@app.post("/goals")
async def create_goal(payload: GoalIn) -> dict[str, Any]:
    goal = Goal(title=payload.title, description=payload.description)
    done = await orch.run_goal(goal)
    return done.model_dump()


@app.get("/goals/{goal_id}")
def get_goal(goal_id: int) -> dict[str, Any]:
    g = store.get_goal(goal_id)
    if g is None:
        raise HTTPException(status_code=404, detail="goal not found")
    tasks = store.list_tasks(goal_id)
    return {"goal": g.model_dump(), "tasks": [t.model_dump() for t in tasks]}


@app.get("/connectors")
def connectors() -> dict[str, Any]:
    reg = orch.registry
    return {name: {"available": c.available()} for name, c in reg.items()}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("rakhsh.api.main:app", host="0.0.0.0", port=int(os.getenv("PORT", "8000")), reload=True)