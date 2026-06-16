import json
from typing import Any, Callable
import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)


def set_cache(key: str, value: Any, expire: int = 60):
    r.set(key, json.dumps(value), ex=expire)
    # register key under a group
    r.sadd(f"cache:{key}:keys", key)


def get_cache(key: str) -> Any:
    return json.loads(r.get(key) or "{}")


def delete_cache(key: str) -> bool:
    r.delete(key)
    r.srem(f"cache:{key}:keys", key)
    return True


def clear_cache() -> bool:
    return r.flushall()


def get_or_set_cache(key: str, func: Callable, expire: int = 60) -> Any:
    if value := get_cache(key):
        return value
    value = func()
    set_cache(key, value, expire)
    return value


def invalidate_cache(key: str) -> bool:
    return delete_cache(key)


def cache_exists(key: str) -> bool:
    return r.exists(key) > 0


def get_version(namespace: str) -> int:
    v = r.get(f"{namespace}:version")
    return int(v) if v is not None else 0


def bump_version(namespace: str) -> int:
    return r.incr(f"{namespace}:version")
