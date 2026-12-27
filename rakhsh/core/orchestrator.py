"""Orchestrator: runs a goal from intake to report."""
from __future__ import annotations

import asyncio
from typing import Any

from rakhsh.core.goal import Goal, GoalStatus
from rakhsh.core.planner import Planner
from rakhsh.core.task import Task, TaskStatus
from rakhsh.memory.store import Store
from rakhsh.connectors import build_registry, get_connector


class Orchestrator:
    def __init__(self, store: Store | None = None, planner: Planner | None = None) -> None:
        self.store = store or Store()
        self.planner = planner or Planner()
        self.registry = build_registry()

    async def run_goal(self, goal: Goal) -> Goal:
        goal = self.store.create_goal(goal)
        goal.status = GoalStatus.planning
        self.store.update_goal_status(goal.id, GoalStatus.planning)
        tasks = self.planner.plan(goal)
        for t in tasks:
            t.goal_id = goal.id
            self.store.create_task(t)
        tasks = self.store.list_tasks(goal.id)

        goal.status = GoalStatus.running
        self.store.update_goal_status(goal.id, GoalStatus.running)

        results: list[str] = []
        for task in tasks:
            if task.depends_on:
                deps = [self._task_by_id(t.id) for t in tasks if t.id in task.depends_on]
                if any(d is None or d.status != TaskStatus.done for d in deps):
                    task.mark(TaskStatus.skipped, error="dependency not done")
                    self.store.update_task(task)
                    continue
            await self._run_task(task, goal)
            self.store.update_task(task)
            if task.result:
                results.append(f"- {task.title}: {task.result}")
            if task.status == TaskStatus.failed:
                goal.status = GoalStatus.failed
                break

        if goal.status != GoalStatus.failed:
            goal.status = GoalStatus.done
        self.store.update_goal_status(goal.id, goal.status)

        tg = get_connector("telegram", self.registry)
        if tg is not None and tg.available():
            summary = "Rakhsh report\nGoal: " + goal.title + "\nStatus: " + goal.status.value + "\n" + "\n".join(results)
            try:
                await tg.run("send", {"text": summary})
            except Exception as e:  # noqa: BLE001
                self.store.remember("error", f"telegram report failed: {e}")

        self.store.remember("last_goal", f"{goal.id}:{goal.title}:{goal.status.value}")
        return goal

    async def _run_task(self, task: Task, goal: Goal) -> None:
        task.status = TaskStatus.running
        if not task.tool:
            task.mark(TaskStatus.done, result="no tool; completed")
            return
        connector = get_connector(task.tool, self.registry)
        if connector is None:
            task.mark(TaskStatus.failed, error=f"unknown tool: {task.tool}")
            return
        if not connector.available():
            task.mark(TaskStatus.failed, error=f"connector not available: {task.tool}")
            return
        action = task.tool.split(".", 1)[1] if "." in task.tool else "run"
        try:
            out = await connector.run(action, task.params)
            task.mark(TaskStatus.done, result=str(out)[:1000])
        except Exception as e:  # noqa: BLE001
            task.mark(TaskStatus.failed, error=str(e)[:500])

    def _task_by_id(self, tid: int) -> Task | None:
        return None