"""GitHub read-only connector."""
from __future__ import annotations

import os
from typing import Any

import httpx

from .base import BaseConnector


class GitHubConnector(BaseConnector):
    name = "github"

    def __init__(
        self,
        token: str | None = None,
        owner: str | None = None,
        repo: str | None = None,
    ) -> None:
        self.token = token or os.getenv("GITHUB_TOKEN")
        self.owner = owner or os.getenv("GITHUB_OWNER")
        self.repo = repo or os.getenv("GITHUB_REPO")

    def available(self) -> bool:
        # Public repositories can be read without a token, but a target must
        # be supplied either in configuration or per action.
        return True

    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "Rakhsh/0.1",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _target(self, params: dict[str, Any]) -> tuple[str, str]:
        owner = params.get("owner") or self.owner
        repo = params.get("repo") or self.repo
        if not owner or not repo:
            raise ValueError(
                "GitHub target is missing; set GITHUB_OWNER and GITHUB_REPO "
                "or pass owner and repo in the task parameters"
            )
        return str(owner), str(repo)

    async def run(self, action: str, params: dict[str, Any]) -> dict[str, Any]:
        owner, repo = self._target(params)
        base = f"https://api.github.com/repos/{owner}/{repo}"

        async with httpx.AsyncClient(timeout=20) as client:
            if action == "repo_info":
                response = await client.get(base, headers=self._headers())
                response.raise_for_status()
                data = response.json()
                return {
                    "full_name": data.get("full_name"),
                    "description": data.get("description"),
                    "stars": data.get("stargazers_count"),
                    "forks": data.get("forks_count"),
                    "default_branch": data.get("default_branch"),
                    "updated_at": data.get("updated_at"),
                }

            if action == "recent_commits":
                limit = max(1, min(int(params.get("limit", 5)), 100))
                response = await client.get(
                    f"{base}/commits",
                    params={"per_page": limit},
                    headers=self._headers(),
                )
                response.raise_for_status()
                return {
                    "commits": [
                        {
                            "sha": commit["sha"][:7],
                            "message": commit["commit"]["message"].splitlines()[0],
                            "author": commit["commit"]["author"].get("name"),
                            "date": commit["commit"]["author"].get("date"),
                        }
                        for commit in response.json()
                    ]
                }

        raise ValueError(f"unknown github action: {action}")
