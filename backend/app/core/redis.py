"""
Redis Client Configuration

Provides a singleton async Redis connection for caching,
event bus, and conversational memory.
"""
import redis.asyncio as redis
from typing import Optional

from app.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

_redis_pool: Optional[redis.Redis] = None

# For ARQ Background Tasks
import arq
from arq.connections import RedisSettings

_arq_pool: Optional[arq.ArqRedis] = None


async def get_redis() -> redis.Redis:
    """Get or create the global Redis connection pool."""
    global _redis_pool
    if _redis_pool is None:
        _redis_pool = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            max_connections=20,
        )
        logger.info("Redis connection pool created.")
    return _redis_pool


async def close_redis() -> None:
    """Close the Redis connection pool on shutdown."""
    global _redis_pool
    if _redis_pool is not None:
        await _redis_pool.close()
        logger.info("Redis connection pool closed.")

async def get_arq_pool() -> arq.ArqRedis:
    """Get or create the ARQ Redis connection pool for background tasks."""
    global _arq_pool
    if _arq_pool is None:
        # Parse the redis url to get connection params for arq
        from urllib.parse import urlparse
        parsed = urlparse(settings.REDIS_URL)
        redis_settings = RedisSettings(
            host=parsed.hostname or 'localhost',
            port=parsed.port or 6379,
            password=parsed.password,
            database=int(parsed.path.lstrip('/')) if parsed.path and parsed.path != '/' else 0
        )
        _arq_pool = await arq.create_pool(redis_settings)
        logger.info("ARQ Redis connection pool created.")
    return _arq_pool

async def close_arq_pool() -> None:
    """Close the ARQ connection pool on shutdown."""
    global _arq_pool
    if _arq_pool is not None:
        await _arq_pool.close()
        _arq_pool = None
        logger.info("ARQ Redis connection pool closed.")
