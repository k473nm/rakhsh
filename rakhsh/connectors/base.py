"""Base connector interface for Rakhsh integrations."""
from __future__ import annotations

from typing import Any, Protocol


class Connector(Protocol):
    name: str

    def available(self) -> bool:
        ...

    async def run(self, action: str, params: dict[str, Any]) -> dict[str, Any]:
        ...


class BaseConnector:
    name = "base"

    def available(self) -> bool:
        return True

    async def run(self, action: str, params: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError(f"action not implemented: {action}")