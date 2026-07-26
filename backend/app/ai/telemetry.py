"""
AI Interaction Logger (Telemetry)

Logs every AI interaction with prompt metadata, token usage,
latency, cost estimates, and cache status for observability.
"""
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from sqlalchemy import Column, DateTime, Float, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSON, UUID

from app.database import Base
from app.core.logging import get_logger

logger = get_logger(__name__)


class AIInteractionLog(Base):
    """
    Persistent log of every AI call made by the platform.
    Used for cost tracking, model evaluation, and audit compliance.
    """
    __tablename__ = "ai_interaction_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    user_id = Column(UUID(as_uuid=True), nullable=True, index=True)

    # Request metadata
    agent_name = Column(String(100), nullable=False, index=True)
    provider = Column(String(50), nullable=False, index=True)
    model = Column(String(100), nullable=False)
    prompt_version = Column(String(50), nullable=True)

    # Tokens & Cost
    prompt_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    estimated_cost_usd = Column(Float, default=0.0)

    # Performance
    latency_ms = Column(Integer, default=0)
    cache_hit = Column(String(10), default="miss")  # "hit" or "miss"

    # Content (truncated for storage efficiency)
    system_prompt_hash = Column(String(64), nullable=True)
    user_prompt_preview = Column(Text, nullable=True)  # First 500 chars
    response_preview = Column(Text, nullable=True)  # First 500 chars

    # Status
    status = Column(String(20), default="success")  # "success", "error", "timeout"
    error_message = Column(Text, nullable=True)

    # Structured metadata
    metadata = Column(JSON, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )


# ── Cost Estimation (per 1M tokens) ──────────────────────
COST_PER_1M_TOKENS = {
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "gpt-4o": {"input": 2.50, "output": 10.00},
    "gpt-4-turbo": {"input": 10.00, "output": 30.00},
    "claude-3-opus-20240229": {"input": 15.00, "output": 75.00},
    "claude-3-sonnet-20240229": {"input": 3.00, "output": 15.00},
    "claude-3-haiku-20240307": {"input": 0.25, "output": 1.25},
    "gemini-1.5-pro": {"input": 1.25, "output": 5.00},
    "gemini-1.5-flash": {"input": 0.075, "output": 0.30},
}


def estimate_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    """Estimate cost in USD for a given model and token counts."""
    rates = COST_PER_1M_TOKENS.get(model, {"input": 0.0, "output": 0.0})
    input_cost = (prompt_tokens / 1_000_000) * rates["input"]
    output_cost = (completion_tokens / 1_000_000) * rates["output"]
    return round(input_cost + output_cost, 6)


async def log_ai_interaction(
    agent_name: str,
    provider: str,
    model: str,
    prompt_tokens: int,
    completion_tokens: int,
    latency_ms: int,
    cache_hit: bool = False,
    status: str = "success",
    error_message: Optional[str] = None,
    tenant_id: Optional[str] = None,
    user_id: Optional[str] = None,
    prompt_version: Optional[str] = None,
    user_prompt_preview: Optional[str] = None,
    response_preview: Optional[str] = None,
    extra_metadata: Optional[Dict[str, Any]] = None,
) -> None:
    """
    Log an AI interaction. Currently logs to structured logger.
    When a DB session is available, also persists to ai_interaction_logs table.
    """
    total_tokens = prompt_tokens + completion_tokens
    cost = estimate_cost(model, prompt_tokens, completion_tokens)

    log_data = {
        "agent": agent_name,
        "provider": provider,
        "model": model,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
        "estimated_cost_usd": cost,
        "latency_ms": latency_ms,
        "cache_hit": "hit" if cache_hit else "miss",
        "status": status,
    }
    if error_message:
        log_data["error"] = error_message
    if tenant_id:
        log_data["tenant_id"] = tenant_id

    logger.info("ai.interaction", extra=log_data)
