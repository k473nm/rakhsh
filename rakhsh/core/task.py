"""Task model: a small step toward a goal."""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    pending = "pending"
    ready = "ready"
    running = "running"
    pending_approval = "pending_approval"
    done = "done"
    failed = "failed"
    skipped = "skipped"


class Task(BaseModel):
    id: Optional[int] = None
    goal_id: int
    title: str = Field(..., min_length=1, max_length=200)
    description: str = ""
    tool: Optional[str] = None
    params: dict[str, Any] = Field(default_factory=dict)
    status: TaskStatus = TaskStatus.pending
    depends_on: list[int] = Field(default_factory=list)
    result: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def mark(
        self,
        status: TaskStatus,
        result: Optional[str] = None,
        error: Optional[str] = None,
    ) -> None:
        self.status = status
        if result is not None:
            self.result = result
        if error is not None:
            self.error = error
        self.updated_at = datetime.utcnow()
