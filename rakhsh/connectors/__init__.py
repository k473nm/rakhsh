"""Connector registry."""
from __future__ import annotations

from typing import Any

from .base import BaseConnector
from .github import GitHubConnector
from .telegram import TelegramConnector


def build_registry() -> dict[str, Any]:
    gh = GitHubConnector()
    tg = TelegramConnector()
    return {"github": gh, "telegram": tg}


def get_connector(name: str, registry: dict[str, Any] | None = None) -> Any:
    reg = registry or build_registry()
    base = name.split(".")[0]
    return reg.get(base)