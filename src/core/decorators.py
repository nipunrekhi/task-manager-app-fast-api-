import typing
from functools import wraps

from pydantic import TypeAdapter

from core.cache import bump_version, get_version, r
from utils.helpers import make_cache_key


def cacheable(namespace: str, ttl: int = 60):
    def decorator(func):
        return_type = typing.get_type_hints(func).get("return")
        print(return_type, "return_type")
        adapter = TypeAdapter(return_type) if return_type else None

        print(adapter, "adapter")

        @wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = make_cache_key(
                namespace, get_version(namespace), args[1:], kwargs
            )

            print(cache_key, "cache_key")

            cached = r.get(cache_key)
            if cached and adapter:
                return adapter.validate_json(cached)

            result = func(*args, **kwargs)
            r.set(cache_key, adapter.dump_json(result) if adapter else result, ex=ttl)
            return result

        return wrapper

    return decorator


def invalidate(namespace: str):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            bump_version(namespace)
            return result

        return wrapper

    return decorator
