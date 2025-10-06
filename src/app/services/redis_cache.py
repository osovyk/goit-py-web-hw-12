from redis import asyncio as aioredis
from app.core.config import settings

_redis = None

def get_redis():
    """Return a singleton Redis async client."""
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(settings.REDIS_URL)
    return _redis
