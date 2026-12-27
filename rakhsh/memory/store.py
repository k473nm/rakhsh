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

    @staticmethod
    def _goal_from_row(row) -> Goal:
        return Goal(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            status=GoalStatus(row["status"]),
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )

    @staticmethod
    def _task_from_row(row) -> Task:
        return Task(
            id=row["id"],
            goal_id=row["goal_id"],
            title=row["title"],
            description=row["description"],
            tool=row["tool"],
            params=json.loads(row["params"] or "{}"),
            status=TaskStatus(row["status"]),
            depends_on=json.loads(row["depends_on"] or "[]"),
            result=row["result"],
            error=row["error"],
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )

    def create_goal(self, goal: Goal) -> Goal:
        now = _now()
        with get_session() as session:
            result = session.execute(
                text(
                    "INSERT INTO goals(title,description,status,created_at,updated_at) "
                    "VALUES(:title,:description,:status,:created,:updated)"
                ),
                {
                    "title": goal.title,
                    "description": goal.description,
                    "status": goal.status.value,
                    "created": now,
                    "updated": now,
                },
            )
            session.commit()
            goal.id = result.lastrowid
        return goal

    def get_goal(self, goal_id: int) -> Optional[Goal]:
        with get_session() as session:
            row = session.execute(
                text("SELECT * FROM goals WHERE id=:id"), {"id": goal_id}
            ).mappings().first()
        return self._goal_from_row(row) if row else None

    def list_goals(self) -> list[Goal]:
        with get_session() as session:
            rows = session.execute(
                text("SELECT * FROM goals ORDER BY id DESC")
            ).mappings().all()
        return [self._goal_from_row(row) for row in rows]

    def update_goal_status(self, goal_id: int, status: GoalStatus) -> None:
        with get_session() as session:
            session.execute(
                text("UPDATE goals SET status=:status, updated_at=:updated WHERE id=:id"),
                {"status": status.value, "updated": _now(), "id": goal_id},
            )
            session.commit()

    def create_task(self, task: Task) -> Task:
        now = _now()
        with get_session() as session:
            result = session.execute(
                text(
                    "INSERT INTO tasks(goal_id,title,description,tool,params,status,"
                    "depends_on,result,error,created_at,updated_at) "
                    "VALUES(:goal_id,:title,:description,:tool,:params,:status,"
                    ":depends_on,:result,:error,:created,:updated)"
                ),
                {
                    "goal_id": task.goal_id,
                    "title": task.title,
                    "description": task.description,
                    "tool": task.tool,
                    "params": json.dumps(task.params),
                    "status": task.status.value,
                    "depends_on": json.dumps(task.depends_on),
                    "result": task.result,
                    "error": task.error,
                    "created": now,
                    "updated": now,
                },
            )
            session.commit()
            task.id = result.lastrowid
        return task

    def get_task(self, task_id: int) -> Optional[Task]:
        with get_session() as session:
            row = session.execute(
                text("SELECT * FROM tasks WHERE id=:id"), {"id": task_id}
            ).mappings().first()
        return self._task_from_row(row) if row else None

    def list_tasks(self, goal_id: int) -> list[Task]:
        with get_session() as session:
            rows = session.execute(
                text("SELECT * FROM tasks WHERE goal_id=:goal_id ORDER BY id"),
                {"goal_id": goal_id},
            ).mappings().all()
        return [self._task_from_row(row) for row in rows]

    def list_pending_approvals(self) -> list[Task]:
        with get_session() as session:
            rows = session.execute(
                text("SELECT * FROM tasks WHERE status=:status ORDER BY id"),
                {"status": TaskStatus.pending_approval.value},
            ).mappings().all()
        return [self._task_from_row(row) for row in rows]

    def update_task(self, task: Task) -> None:
        with get_session() as session:
            session.execute(
                text(
                    "UPDATE tasks SET status=:status, result=:result, error=:error, "
                    "updated_at=:updated WHERE id=:id"
                ),
                {
                    "status": task.status.value,
                    "result": task.result,
                    "error": task.error,
                    "updated": _now(),
                    "id": task.id,
                },
            )
            session.commit()

    def remember(self, key: str, value: str) -> None:
        with get_session() as session:
            session.execute(
                text("INSERT INTO memory(key,value,created_at) VALUES(:key,:value,:created)"),
                {"key": key, "value": value, "created": _now()},
            )
            session.commit()

    def recall(self, key: str) -> list[str]:
        with get_session() as session:
            rows = session.execute(
                text("SELECT value FROM memory WHERE key=:key ORDER BY id DESC"),
                {"key": key},
            ).scalars().all()
        return list(rows)
