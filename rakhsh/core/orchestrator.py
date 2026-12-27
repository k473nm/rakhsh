"""Orchestrator: plans, executes, and records goal progress."""
from __future__ import annotations

from rakhsh.core.goal import Goal, GoalStatus
from rakhsh.core.planner import Planner
from rakhsh.core.task import Task, TaskStatus
from rakhsh.memory.store import Store
from rakhsh.connectors import build_registry, get_connector
from rakhsh.security.approval import requires_approval


class Orchestrator:
    def __init__(
        self,
        store: Store | None = None,
        planner: Planner | None = None,
    ) -> None:
        self.store = store or Store()
        self.planner = planner or Planner()
        self.registry = build_registry()

    async def run_goal(self, goal: Goal) -> Goal:
        goal = self.store.create_goal(goal)
        self.store.update_goal_status(goal.id, GoalStatus.planning)

        planned_tasks = self.planner.plan(goal)
        for task in planned_tasks:
            task.goal_id = goal.id
            self.store.create_task(task)

        self.store.update_goal_status(goal.id, GoalStatus.running)
        await self._execute_ready_tasks(goal.id)
        return self.store.get_goal(goal.id) or goal

    async def _execute_ready_tasks(self, goal_id: int) -> None:
        tasks = self.store.list_tasks(goal_id)
        by_id = {task.id: task for task in tasks}
        failed = False
        waiting_for_approval = False

        for task in tasks:
            if task.status not in {TaskStatus.pending, TaskStatus.ready}:
                waiting_for_approval |= task.status == TaskStatus.pending_approval
                failed |= task.status == TaskStatus.failed
                continue

            dependencies = [by_id.get(task_id) for task_id in task.depends_on]
            if any(dependency is None for dependency in dependencies):
                task.mark(TaskStatus.failed, error="unknown task dependency")
                self.store.update_task(task)
                failed = True
                continue
            if any(dependency.status != TaskStatus.done for dependency in dependencies):
                task.mark(TaskStatus.skipped, error="dependency not completed")
                self.store.update_task(task)
                continue

            if task.tool and requires_approval(task.tool):
                task.mark(
                    TaskStatus.pending_approval,
                    error="waiting for explicit user approval",
                )
                self.store.update_task(task)
                waiting_for_approval = True
                continue

            await self._run_task(task)
            self.store.update_task(task)
            failed |= task.status == TaskStatus.failed

        self._refresh_goal_status(goal_id, failed, waiting_for_approval)

    def _refresh_goal_status(
        self,
        goal_id: int,
        had_failure: bool = False,
        waiting_for_approval: bool = False,
    ) -> None:
        tasks = self.store.list_tasks(goal_id)
        if any(task.status == TaskStatus.pending_approval for task in tasks):
            status = GoalStatus.running
        elif had_failure or any(task.status == TaskStatus.failed for task in tasks):
            status = GoalStatus.failed
        elif any(task.status in {TaskStatus.pending, TaskStatus.ready, TaskStatus.running} for task in tasks):
            status = GoalStatus.running
        else:
            status = GoalStatus.done
        self.store.update_goal_status(goal_id, status)

    async def approve_task(self, task_id: int, approved: bool) -> Task:
        task = self.store.get_task(task_id)
        if task is None:
            raise ValueError("task not found")
        if task.status != TaskStatus.pending_approval:
            raise ValueError("task is not waiting for approval")

        if not approved:
            task.mark(TaskStatus.skipped, error="rejected by user")
            self.store.update_task(task)
            self._refresh_goal_status(task.goal_id)
            return task

        await self._run_task(task, explicitly_approved=True)
        self.store.update_task(task)
        self._execute_following_tasks(task.goal_id)
        return self.store.get_task(task_id) or task

    def _execute_following_tasks(self, goal_id: int) -> None:
        # A later API request can resume remaining work; do not silently run
        # additional external side effects after a single approval.
        tasks = self.store.list_tasks(goal_id)
        if any(task.status == TaskStatus.pending_approval for task in tasks):
            self._refresh_goal_status(goal_id)
        elif all(task.status in {TaskStatus.done, TaskStatus.skipped} for task in tasks):
            self.store.update_goal_status(goal_id, GoalStatus.done)
        elif any(task.status == TaskStatus.failed for task in tasks):
            self.store.update_goal_status(goal_id, GoalStatus.failed)

    async def _run_task(self, task: Task, explicitly_approved: bool = False) -> None:
        if task.tool and requires_approval(task.tool) and not explicitly_approved:
            task.mark(TaskStatus.pending_approval, error="approval required")
            return

        if not task.tool:
            task.mark(
                TaskStatus.failed,
                error="planner produced a task without an executable tool",
            )
            return

        connector = get_connector(task.tool, self.registry)
        if connector is None:
            task.mark(TaskStatus.failed, error=f"unknown connector: {task.tool}")
            return
        if not connector.available():
            task.mark(TaskStatus.failed, error=f"connector unavailable: {task.tool}")
            return

        action = task.tool.split(".", 1)[1] if "." in task.tool else "run"
        task.mark(TaskStatus.running)
        try:
            result = await connector.run(action, task.params)
            task.mark(TaskStatus.done, result=str(result)[:1000])
        except Exception as exc:  # noqa: BLE001
            task.mark(TaskStatus.failed, error=str(exc)[:500])
