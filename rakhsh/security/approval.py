"""Human approval gate for sensitive actions."""
from __future__ import annotations

SENSITIVE_ACTIONS = {"telegram.send", "github.write", "calendar.write", "drive.write"}


def requires_approval(action: str) -> bool:
    return action in SENSITIVE_ACTIONS


def approve(action: str, approved: bool) -> bool:
    if requires_approval(action) and not approved:
        return False
    return True