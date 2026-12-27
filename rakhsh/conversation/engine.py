"""Conversation engine backed by a local Ollama model."""
from __future__ import annotations

import os
from typing import Any

import httpx

SYSTEM_PROMPT = """تو رخش هستی؛ دستیار هوشمند فارسی‌زبان و بخشی از یک عامل چندابزاری.
پاسخ‌ها را طبیعی، دقیق، روشن و متناسب با پرسش کاربر به فارسی بده؛ اگر کاربر انگلیسی نوشت،
به انگلیسی پاسخ بده. اگر پاسخ را نمی‌دانی، صادقانه بگو. اطلاعات یا نتیجه اجرای ابزاری را جعل نکن.
در این نسخه فقط گفت‌وگو می‌کنی و اجازه اجرای عملیات خارجی، ارسال پیام، تغییر مخزن یا دسترسی به
حساب‌ها را نداری. برای چنین درخواست‌هایی توضیح بده که قابلیت اجرایی باید جداگانه فعال و تأیید شود.
پاسخ‌ها را بی‌دلیل طولانی نکن و از سابقه همین گفت‌وگو برای حفظ پیوستگی استفاده کن.
"""


class ConversationError(RuntimeError):
    """Raised when the configured chat model cannot answer."""


class ConversationEngine:
    def __init__(self) -> None:
        self.base_url = os.getenv("RAKHSH_OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
        self.model = os.getenv("RAKHSH_CHAT_MODEL", "qwen2.5:3b")
        self.timeout = float(os.getenv("RAKHSH_CHAT_TIMEOUT", "90"))

    async def reply(self, messages: list[dict[str, str]]) -> str:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": "system", "content": SYSTEM_PROMPT}, *messages],
            "stream": False,
            "options": {"temperature": 0.6},
        }
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(f"{self.base_url}/api/chat", json=payload)
                response.raise_for_status()
                data = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise ConversationError(
                "مدل گفت‌وگو در دسترس نیست. Ollama را اجرا کن، مدل "
                f"{self.model} را دریافت کن و دوباره تلاش کن. جزئیات: {exc}"
            ) from exc

        answer = data.get("message", {}).get("content", "")
        if not isinstance(answer, str) or not answer.strip():
            raise ConversationError("مدل پاسخ متنی معتبری برنگرداند.")
        return answer.strip()
