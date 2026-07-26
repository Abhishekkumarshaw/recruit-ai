"""
AI Response Cache

Hashes prompt+model combinations and stores results in Redis
with configurable TTL. Prevents redundant LLM calls for identical inputs.
"""
import hashlib
import json
from typing import Any, Dict, Optional

from app.core.redis import get_redis
from app.core.logging import get_logger

logger = get_logger(__name__)

DEFAULT_TTL_SECONDS = 3600  # 1 hour


def _build_cache_key(
    system_prompt: str,
    user_prompt: str,
    model: str,
    temperature: float,
) -> str:
    """Build a deterministic cache key from prompt + model parameters."""
    raw = f"{model}:{temperature}:{system_prompt}:{user_prompt}"
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    return f"ai:cache:{digest}"


async def get_cached_response(
    system_prompt: str,
    user_prompt: str,
    model: str,
    temperature: float = 0.3,
) -> Optional[Dict[str, Any]]:
    """
    Look up a cached AI response.
    Returns the parsed JSON dict if found, or None.
    """
    try:
        r = await get_redis()
        key = _build_cache_key(system_prompt, user_prompt, model, temperature)
        cached = await r.get(key)
        if cached:
            logger.info("ai.cache.hit", extra={"key": key[:24]})
            return json.loads(cached)
        logger.debug("ai.cache.miss", extra={"key": key[:24]})
        return None
    except Exception as e:
        logger.warning(f"ai.cache.read_error: {e}")
        return None


async def set_cached_response(
    system_prompt: str,
    user_prompt: str,
    model: str,
    temperature: float,
    response: Dict[str, Any],
    ttl: int = DEFAULT_TTL_SECONDS,
) -> None:
    """Store an AI response in the cache."""
    try:
        r = await get_redis()
        key = _build_cache_key(system_prompt, user_prompt, model, temperature)
        await r.set(key, json.dumps(response, default=str), ex=ttl)
        logger.debug("ai.cache.set", extra={"key": key[:24], "ttl": ttl})
    except Exception as e:
        logger.warning(f"ai.cache.write_error: {e}")


async def invalidate_cache(pattern: str = "ai:cache:*") -> int:
    """Invalidate cached AI responses matching a pattern. Returns count deleted."""
    try:
        r = await get_redis()
        keys = []
        async for key in r.scan_iter(match=pattern):
            keys.append(key)
        if keys:
            deleted = await r.delete(*keys)
            logger.info(f"ai.cache.invalidated count={deleted}")
            return deleted
        return 0
    except Exception as e:
        logger.warning(f"ai.cache.invalidate_error: {e}")
        return 0
