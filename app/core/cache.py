import json
from redis import Redis
from redis.exceptions import RedisError
from app.core.config import settings

class CacheClient:
    def __init__(self) -> None:
        self._memory: dict[str, str] = {}
        try:
            self._redis = Redis.from_url(settings.redis_url, decode_responses=True, socket_connect_timeout=1)
            self._redis.ping()
        except RedisError:
            self._redis = None

    def get_json(self, key: str):
        raw = self._redis.get(key) if self._redis else self._memory.get(key)
        return json.loads(raw) if raw else None

    def set_json(self, key: str, value, ttl: int = 300) -> None:
        raw = json.dumps(value, default=str)
        if self._redis:
            self._redis.setex(key, ttl, raw)
        else:
            self._memory[key] = raw

cache = CacheClient()
