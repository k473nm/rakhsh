import asyncio

from rakhsh.connectors.github import GitHubConnector


def test_github_available():
    c = GitHubConnector()
    assert c.available() is True


def test_github_unknown_action():
    c = GitHubConnector()
    try:
        asyncio.run(c.run("nope", {}))
    except ValueError:
        return
    raise AssertionError("expected ValueError")