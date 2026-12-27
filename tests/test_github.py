import asyncio

from rakhsh.connectors.github import GitHubConnector


def test_github_available():
    connector = GitHubConnector()
    assert connector.available() is True


def test_github_requires_explicit_target():
    connector = GitHubConnector(owner=None, repo=None)
    try:
        asyncio.run(connector.run("repo_info", {}))
    except ValueError as exc:
        assert "GITHUB_OWNER" in str(exc)
    else:
        raise AssertionError("expected missing-target ValueError")


def test_github_unknown_action():
    connector = GitHubConnector(owner="octocat", repo="hello-world")
    try:
        asyncio.run(connector.run("nope", {}))
    except ValueError as exc:
        assert "unknown github action" in str(exc)
    else:
        raise AssertionError("expected ValueError")
