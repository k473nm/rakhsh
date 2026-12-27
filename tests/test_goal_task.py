from rakhsh.core.goal import Goal, GoalStatus
from rakhsh.core.task import Task, TaskStatus


def test_goal_defaults():
    g = Goal(title="t")
    assert g.status == GoalStatus.pending
    assert g.id is None


def test_task_defaults():
    t = Task(goal_id=1, title="x")
    assert t.status == TaskStatus.pending
    assert t.params == {}