"""Telegram reporting connector."""
from __future__ import annotations

import os
from typing import Any

import httpx

from .base import BaseConnector


class TelegramConnector(BaseConnector):
    name = "telegram"

    def __init__(self, token: str | None = None, chat_id: str | None = None) -> None:
        self.token = token or os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = chat_id or os.getenv("TELEGRAM_CHAT_ID")

    def available(self) -> bool:
        return bool(self.token and self.chat_id)

    async def run(self, action: str, params: dict[str, Any]) -> dict[str, Any]:
        if not self.available():
            raise RuntimeError("telegram not configured: set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID")
        if action != "send":
            raise ValueError(f"unknown telegram action: {action}")
        text = params.get("text") or params.get("message") or "Rakhsh report"
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.post(
                f"https://api.telegram.org/bot{self.token}/sendMessage",
                json={"chat_id": self.chat_id, "text": text, "parse_mode": "HTML"},
            )
            r.raise_for_status()
            d = r.json()
            return {"ok": d.get("ok"), "message_id": (d.get("result") or {}).get("message_id")}