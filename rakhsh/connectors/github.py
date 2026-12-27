"""GitHub read-only connector."""
from __future__ import annotations

import os
from typing import Any

import httpx

from .base import BaseConnector


class GitHubConnector(BaseConnector):
    name = "github"

    def __init__(self, token: str | None = None, owner: str | None = None, repo: str | None = None) -> None:
        self.token = token or os.getenv("GITHUB_TOKEN")
        self.owner = owner or os.getenv("GITHUB_OWNER", "k473nm")
        self.repo = repo or os.getenv("GITHUB_REPO", "bioatlas")

    def available(self) -> bool:
        return True

    def _headers(self) -> dict[str, str]:
        h = {"Accept": "application/vnd.github+json", "User-Agent": "Rakhsh/0.1"}
        if self.token:
            h["Authorization"] = f"Bearer {self.token}"
        return h

    async def run(self, action: str, params: dict[str, Any]) -> dict[str, Any]:
        owner = params.get("owner", self.owner)
        repo = params.get("repo", self.repo)
        base = "https://api.github.com"
        async with httpx.AsyncClient(timeout=20) as client:
            if action == "repo_info":
                r = await client.get(f"{base}/repos/{owner}/{repo}", headers=self._headers())
                r.raise_for_status()
                d = r.json()
                return {"full_name": d.get("full_name"), "description": d.get("description"), "stars": d.get("stargazers_count"), "forks": d.get("forks_count"), "default_branch": d.get("default_branch"), "updated_at": d.get("updated_at")}
            if action == "recent_commits":
                limit = int(params.get("limit", 5))
                r = await client.get(f"{base}/repos/{owner}/{repo}/commits", params={"per_page": limit}, headers=self._headers())
                r.raise_for_status()
                return {"commits": [{"sha": c["sha"][:7], "message": c["commit"]["message"].splitlines()[0], "author": c["commit"]["author"].get("name"), "date": c["commit"]["author"].get("date")} for c in r.json()]}
            raise ValueError(f"unknown github action: {action}")