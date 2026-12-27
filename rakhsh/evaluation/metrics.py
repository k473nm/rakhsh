"""Simple evaluation metrics for Rakhsh runs."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RunMetrics:
    total_tasks: int = 0
    done: int = 0
    failed: int = 0
    skipped: int = 0

    @property
    def success_rate(self) -> float:
        if self.total_tasks == 0:
            return 0.0
        return self.done / self.total_tasks

    def from_tasks(self, tasks) -> "RunMetrics":
        self.total_tasks = len(tasks)
        self.done = sum(1 for t in tasks if t.status.value == "done")
        self.failed = sum(1 for t in tasks if t.status.value == "failed")
        self.skipped = sum(1 for t in tasks if t.status.value == "skipped")
        return self