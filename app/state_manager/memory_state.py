import json
from typing import Any, Dict, List, Optional

import redis


class RedisMemory:
    def __init__(
        self,
        host: str = "redis",
        port: int = 6379,
        db: int = 0,
        ttl_seconds: int = 3600,
        max_history_turns: int = 100,
    ):
        self.client = redis.Redis(host=host, port=port, db=db, decode_responses=True)
        self.ttl = ttl_seconds
        self.max_history_turns = max_history_turns

    def save_state(self, session_id: str, state: Dict[str, Any]) -> None:
        self.client.setex(session_id, self.ttl, json.dumps(state))

    def get_state(self, session_id: str) -> Optional[Dict[str, Any]]:
        value = self.client.get(session_id)
        return json.loads(value) if value else None

    def clear_state(self, session_id: str) -> None:
        self.client.delete(session_id)

    def append_turn(self, session_id: str, question: str, answer: str) -> None:
        key = f"thread:{session_id}"
        turn = json.dumps({"question": question, "answer": answer})
        with self.client.pipeline() as pipeline:
            pipeline.rpush(key, turn)
            pipeline.ltrim(key, -self.max_history_turns, -1)
            pipeline.expire(key, self.ttl)
            pipeline.execute()

    def get_chat_history(self, session_id: str) -> List[Dict[str, str]]:
        key = f"thread:{session_id}"
        with self.client.pipeline() as pipeline:
            pipeline.lrange(key, 0, -1)
            pipeline.expire(key, self.ttl)
            history, _ = pipeline.execute()
        return [json.loads(item) for item in history]

    def clear_chat_history(self, session_id: str) -> None:
        self.client.delete(f"thread:{session_id}")
