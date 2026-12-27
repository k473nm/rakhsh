"""CRUD store for goals, tasks and memory."""
from __future__ import annotations

import json
from datetime import datetime
from typing import Optional

from sqlalchemy import text

from .db import get_session, init_db

from rakhsh.core.goal import Goal, GoalStatus
from rakhsh.core.task import Task, TaskStatus


def _now() -> str:
    return datetime.utcnow().isoformat()


class Store:
    def __init__(self) -> None:
        init_db()

    def create_goal(self, goal: Goal) -> Goal:
        with get_session() as s:
            res = s.execute(
                text("INSERT INTO goals(title,description,status,created_at,updated_at) VALUES(:t,:d,:st,:c,:u)"),
                {"t": goal.title, "d": goal.description, "st": goal.status.value, "c": _now(), "u": _now()},
            )
            s.commit()
            goal.id = res.lastrowid
        return goal

    def get_goal(self, goal_id: int) -> Optional[Goal]:
        with get_session() as s:
            row = s.execute(text("SELECT * FROM goals WHERE id=:id"), {"id": goal_id}).mappings().first()
        if not row:
            return None
        return Goal(id=row["id"], title=row["title"], description=row["description"], status=GoalStatus(row["status"]), created_at=datetime.fromisoformat(row["created_at"]), updated_at=datetime.fromisoformat(row["updated_at"]))

    def list_goals(self) -> list[Goal]:
        with get_session() as s:
            rows = s.execute(text("SELECT * FROM goals ORDER BY id DESC")).mappings().all()
        return [Goal(id=r["id"], title=r["title"], description=r["description"], status=GoalStatus(r["status"]), created_at=datetime.fromisoformat(r["created_at"]), updated_at=datetime.fromisoformat(r["updated_at"])) for r in rows]

    def update_goal_status(self, goal_id: int, status: GoalStatus) -> None:
        with get_session() as s:
            s.execute(text("UPDATE goals SET status=:st, updated_at=:u WHERE id=:id"), {"st": status.value, "u": _now(), "id": goal_id})
            s.commit()

    def create_task(self, task: Task) -> Task:
        with get_session() as s:
            res = s.execute(
                text("INSERT INTO tasks(goal_id,title,description,tool,params,status,depends_on,result,error,created_at,updated_at) VALUES(:g,:t,:d,:tool,:p,:st,:dep,:r,:e,:c,:u)"),
                {"g": task.goal_id, "t": task.title, "d": task.description, "tool": task.tool, "p": json.dumps(task.params), "st": task.status.value, "dep": json.dumps(task.depends_on), "r": task.result, "e": task.error, "c": _now(), "u": _now()},
            )
            s.commit()
            task.id = res.lastrowid
        return task

    def list_tasks(self, goal_id: int) -> list[Task]:
        with get_session() as s:
            rows = s.execute(text("SELECT * FROM tasks WHERE goal_id=:g ORDER BY id"), {"g": goal_id}).mappings().all()
        out = []
        for r in rows:
            out.append(Task(id=r["id"], goal_id=r["goal_id"], title=r["title"], description=r["description"], tool=r["tool"], params=json.loads(r["params"] or "{}"), status=TaskStatus(r["status"]), depends_on=json.loads(r["depends_on"] or "[]"), result=r["result"], error=r["error"], created_at=datetime.fromisoformat(r["created_at"]), updated_at=datetime.fromisoformat(r["updated_at"])))
        return out

    def update_task(self, task: Task) -> None:
        with get_session() as s:
            s.execute(
                text("UPDATE tasks SET status=:st, result=:r, error=:e, updated_at=:u WHERE id=:id"),
                {"st": task.status.value, "r": task.result, "e": task.error, "u": _now(), "id": task.id},
            )
            s.commit()

    def remember(self, key: str, value: str) -> None:
        with get_session() as s:
            s.execute(text("INSERT INTO memory(key,value,created_at) VALUES(:k,:v,:c)"), {"k": key, "v": value, "c": _now()})
            s.commit()

    def recall(self, key: str) -> list[str]:
        with get_session() as s:
            rows = s.execute(text("SELECT value FROM memory WHERE key=:k ORDER BY id DESC"), {"k": key}).scalars().all()
        return list(rows)