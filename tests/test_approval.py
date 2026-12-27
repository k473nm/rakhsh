from rakhsh.core.task import Task, TaskStatus
from rakhsh.security.approval import approve, requires_approval


def test_sensitive_actions_require_explicit_approval():
    assert requires_approval("telegram.send")
    assert not approve("telegram.send", False)
    assert approve("telegram.send", True)
    assert approve("github.repo_info", False)


def test_task_without_tool_is_not_reported_as_success():
    from rakhsh.core.orchestrator import Orchestrator

    class FakeStore:
        pass

    orchestrator = Orchestrator(store=FakeStore())
    task = Task(goal_id=1, title="unexecutable task")

    import asyncio
    asyncio.run(orchestrator._run_task(task))

    assert task.status == TaskStatus.failed
    assert "without an executable tool" in task.error


def test_sensitive_task_is_held_until_approved():
    from rakhsh.core.orchestrator import Orchestrator

    class FakeStore:
        pass

    orchestrator = Orchestrator(store=FakeStore())
    task = Task(goal_id=1, title="send message", tool="telegram.send")

    import asyncio
    asyncio.run(orchestrator._run_task(task))

    assert task.status == TaskStatus.pending_approval
    assert task.error == "approval required"
