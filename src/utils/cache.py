"""Simple in-memory cache with optional Redis backend."""

import time
import json
import os


class InMemoryCache:
    """Basic TTL cache for caching repeated ticker lookups."""

    def __init__(self, default_ttl: int = 300):
        self._store: dict[str, dict] = {}
        self._ttl = default_ttl

    def get(self, key: str):
        if key in self._store:
            entry = self._store[key]
            if time.time() - entry["timestamp"] < self._ttl:
                return entry["value"]
            else:
                del self._store[key]
        return None

    def set(self, key: str, value, ttl: int = None):
        self._store[key] = {
            "value": value,
            "timestamp": time.time(),
            "ttl": ttl or self._ttl
        }

    def delete(self, key: str):
        self._store.pop(key, None)

    def clear(self):
        self._store.clear()

    def size(self) -> int:
        return len(self._store)


class RedisCache:
    """Redis-backed cache. Falls back to in-memory if Redis is unavailable."""

    def __init__(self, redis_url: str = None, default_ttl: int = 300):
        self._ttl = default_ttl
        self._redis = None
        self._fallback = InMemoryCache(default_ttl)

        url = redis_url or os.getenv("REDIS_URL", "redis://localhost:6379")
        try:
            import redis
            self._redis = redis.from_url(url, decode_responses=True)
            self._redis.ping()
        except Exception:
            self._redis = None

    def get(self, key: str):
        if self._redis:
            try:
                val = self._redis.get(key)
                if val:
                    return json.loads(val)
            except Exception:
                pass
        return self._fallback.get(key)

    def set(self, key: str, value, ttl: int = None):
        ttl = ttl or self._ttl
        if self._redis:
            try:
                self._redis.setex(key, ttl, json.dumps(value, default=str))
                return
            except Exception:
                pass
        self._fallback.set(key, value, ttl)

    def delete(self, key: str):
        if self._redis:
            try:
                self._redis.delete(key)
                return
            except Exception:
                pass
        self._fallback.delete(key)


# default cache instance
cache = InMemoryCache()
