"""Planner: turns a goal into a list of tasks (rule-based, LLM-free)."""
from __future__ import annotations

from typing import Callable, Optional

from .goal import Goal
from .task import Task


# A plan is a list of (title, tool, params) tuples.
PlanStep = tuple[str, Optional[str], dict]


class Planner:
    """Deterministic planner. Rules map keywords to steps."""

    def __init__(self) -> None:
        self.rules: list[tuple[list[str], list[PlanStep]]] = []
        self._register_defaults()

    def _register_defaults(self) -> None:
        self.rules.append(
            (
                ["github", "ریپو", "repo", "مخزن", "کامیت"],
                [
                    ("خواندن اطلاعات مخزن GitHub", "github.repo_info", {}),
                    ("دریافت آخرین کامیت‌ها", "github.recent_commits", {"limit": 5}),
                ],
            )
        )
        self.rules.append(
            (
                ["گزارش", "report", "تلگرام", "telegram"],
                [("ارسال گزارش به تلگرام", "telegram.send", {})],
            )
        )

    def plan(self, goal: Goal, context: Optional[dict] = None) -> list[Task]:
        text = (goal.title + " " + goal.description).lower()
        steps: list[PlanStep] = []
        for keywords, plan_steps in self.rules:
            if any(k in text for k in keywords):
                steps.extend(plan_steps)
        if not steps:
            steps = [("بررسی هدف و جمع‌آوری اطلاعات", None, {})]
        tasks: list[Task] = []
        for i, (title, tool, params) in enumerate(steps):
            tasks.append(
                Task(
                    goal_id=goal.id or 0,
                    title=title,
                    tool=tool,
                    params=dict(params),
                    status="ready",
                )
            )
        return tasks

    def register_rule(self, keywords: list[str], steps: list[PlanStep]) -> None:
        self.rules.append((keywords, steps))