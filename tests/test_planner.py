from rakhsh.core.goal import Goal
from rakhsh.core.planner import Planner


def test_planner_github():
    p = Planner()
    g = Goal(title="بررسی مخزن github", description="")
    g.id = 1
    tasks = p.plan(g)
    assert len(tasks) >= 1
    assert any(t.tool and t.tool.startswith("github") for t in tasks)


def test_planner_fallback():
    p = Planner()
    g = Goal(title="کار عمومی", description="")
    g.id = 2
    tasks = p.plan(g)
    assert len(tasks) == 1
    assert tasks[0].tool is None