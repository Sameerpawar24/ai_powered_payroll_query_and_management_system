import hashlib
import json
from src.core.redis import redis_client
from src.core.config import settings


def _hash_query(query: str) -> str:
    return hashlib.sha256(query.strip().lower().encode()).hexdigest()


def cache_key(user_id: int, query: str) -> str:
    return f"ai:{user_id}:{_hash_query(query)}"


def get_ai_cache(user_id: int, query: str):
    key = cache_key(user_id, query)
    data = redis_client.get(key)
    return json.loads(data) if data else None


def set_ai_cache(user_id: int, query: str, response: dict):
    key = cache_key(user_id, query)
    redis_client.setex(key, settings.REDIS_TTL, json.dumps(response))


def invalidate_ai_cache(user_id: int):
    for key in redis_client.scan_iter(f"ai:{user_id}:*"):
        redis_client.delete(key)
