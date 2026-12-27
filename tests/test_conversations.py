import os
import tempfile

os.environ["RAKHSH_DB"] = os.path.join(tempfile.gettempdir(), "rakhsh_conversations_test.db")
try:
    os.remove(os.environ["RAKHSH_DB"])
except FileNotFoundError:
    pass

from rakhsh.memory.db import init_db
from rakhsh.memory.conversations import ConversationStore


def test_conversation_history_is_persistent_and_ordered():
    init_db()
    store = ConversationStore()
    store.add_message("session-a", "user", "سلام")
    store.add_message("session-a", "assistant", "سلام! چطور کمک کنم؟")
    store.add_message("session-b", "user", "این پیام متعلق به نشست دیگری است")

    assert store.history("session-a") == [
        {"role": "user", "content": "سلام"},
        {"role": "assistant", "content": "سلام! چطور کمک کنم؟"},
    ]


def test_conversation_history_is_limited_to_recent_messages():
    init_db()
    store = ConversationStore()
    for index in range(5):
        store.add_message("session-limit", "user", f"پیام {index}")
    assert [item["content"] for item in store.history("session-limit", limit=2)] == [
        "پیام 3", "پیام 4"
    ]
