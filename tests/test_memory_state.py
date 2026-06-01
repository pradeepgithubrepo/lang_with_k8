import json
from unittest.mock import MagicMock

from app.state_manager.memory_state import RedisMemory


def make_memory():
    memory = RedisMemory(ttl_seconds=30, max_history_turns=2)
    memory.client = MagicMock()
    pipeline = memory.client.pipeline.return_value.__enter__.return_value
    return memory, pipeline


def test_append_turn_pipelines_write_trim_and_expiry():
    memory, pipeline = make_memory()

    memory.append_turn("session", "question", "answer")

    pipeline.rpush.assert_called_once_with(
        "thread:session", json.dumps({"question": "question", "answer": "answer"})
    )
    pipeline.ltrim.assert_called_once_with("thread:session", -2, -1)
    pipeline.expire.assert_called_once_with("thread:session", 30)
    pipeline.execute.assert_called_once_with()


def test_get_chat_history_refreshes_expiry_and_deserializes_items():
    memory, pipeline = make_memory()
    pipeline.execute.return_value = ([json.dumps({"question": "q", "answer": "a"})], True)

    history = memory.get_chat_history("session")

    pipeline.lrange.assert_called_once_with("thread:session", 0, -1)
    pipeline.expire.assert_called_once_with("thread:session", 30)
    assert history == [{"question": "q", "answer": "a"}]
