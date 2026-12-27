import os
import tempfile

os.environ["RAKHSH_DB"] = os.path.join(tempfile.gettempdir(), "rakhsh_test.db")
try:
    os.remove(os.environ["RAKHSH_DB"])
except FileNotFoundError:
    pass

from rakhsh.memory.store import Store
from rakhsh.core.goal import Goal, GoalStatus


def test_store_goal_task():
    s = Store()
    g = s.create_goal(Goal(title="g1"))
    assert g.id is not None
    assert s.get_goal(g.id).title == "g1"
    s.update_goal_status(g.id, GoalStatus.done)
    assert s.get_goal(g.id).status == GoalStatus.done
    assert len(s.list_goals()) >= 1


def test_memory_kv():
    s = Store()
    s.remember("k", "v1")
    s.remember("k", "v2")
    assert s.recall("k")[0] == "v2"