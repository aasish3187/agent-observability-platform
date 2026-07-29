"""
Cost Engine — computes cost from token usage × model pricing,
generates optimization recommendations, and forecasts.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any, Dict, List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.cost import CostRecord, ModelPricing
from backend.models.event import Event

# ── Default pricing table (loaded into DB via seed) ──────
DEFAULT_MODEL_PRICING = [
    {
        "model_name": "gpt-4",
        "provider": "openai",
        "input_cost_per_1k_tokens": Decimal("0.03"),
        "output_cost_per_1k_tokens": Decimal("0.06"),
    },
    {
        "model_name": "gpt-4-turbo",
        "provider": "openai",
        "input_cost_per_1k_tokens": Decimal("0.01"),
        "output_cost_per_1k_tokens": Decimal("0.03"),
    },
    {
        "model_name": "gpt-4o",
        "provider": "openai",
        "input_cost_per_1k_tokens": Decimal("0.005"),
        "output_cost_per_1k_tokens": Decimal("0.015"),
    },
    {
        "model_name": "gpt-3.5-turbo",
        "provider": "openai",
        "input_cost_per_1k_tokens": Decimal("0.0005"),
        "output_cost_per_1k_tokens": Decimal("0.0015"),
    },
    {
        "model_name": "claude-3.5-sonnet",
        "provider": "anthropic",
        "input_cost_per_1k_tokens": Decimal("0.003"),
        "output_cost_per_1k_tokens": Decimal("0.015"),
    },
    {
        "model_name": "claude-3-opus",
        "provider": "anthropic",
        "input_cost_per_1k_tokens": Decimal("0.015"),
        "output_cost_per_1k_tokens": Decimal("0.075"),
    },
    {
        "model_name": "claude-3-haiku",
        "provider": "anthropic",
        "input_cost_per_1k_tokens": Decimal("0.00025"),
        "output_cost_per_1k_tokens": Decimal("0.00125"),
    },
    {
        "model_name": "gemini-1.5-pro",
        "provider": "google",
        "input_cost_per_1k_tokens": Decimal("0.00125"),
        "output_cost_per_1k_tokens": Decimal("0.005"),
    },
    {
        "model_name": "gemini-1.5-flash",
        "provider": "google",
        "input_cost_per_1k_tokens": Decimal("0.000075"),
        "output_cost_per_1k_tokens": Decimal("0.0003"),
    },
    {
        "model_name": "llama-3.1-70b",
        "provider": "meta",
        "input_cost_per_1k_tokens": Decimal("0.00059"),
        "output_cost_per_1k_tokens": Decimal("0.00079"),
    },
    {
        "model_name": "llama-3.1-8b",
        "provider": "meta",
        "input_cost_per_1k_tokens": Decimal("0.00005"),
        "output_cost_per_1k_tokens": Decimal("0.00008"),
    },
    {
        "model_name": "meta-llama/Meta-Llama-3-8B-Instruct",
        "provider": "huggingface",
        "input_cost_per_1k_tokens": Decimal("0.00005"),
        "output_cost_per_1k_tokens": Decimal("0.00008"),
    },
    {
        "model_name": "mistralai/Mistral-7B-Instruct-v0.2",
        "provider": "huggingface",
        "input_cost_per_1k_tokens": Decimal("0.00004"),
        "output_cost_per_1k_tokens": Decimal("0.00006"),
    },
    {
        "model_name": "Qwen/Qwen1.5-14B-Chat",
        "provider": "huggingface",
        "input_cost_per_1k_tokens": Decimal("0.00010"),
        "output_cost_per_1k_tokens": Decimal("0.00015"),
    },
]

# In-memory pricing cache (loaded from DB on startup)
_pricing_cache: Dict[str, Dict[str, Decimal]] = {}


async def load_pricing_cache(db: AsyncSession) -> None:
    """Load model pricing from DB into in-memory cache."""
    global _pricing_cache
    result = await db.execute(select(ModelPricing))
    for row in result.scalars().all():
        _pricing_cache[row.model_name.lower()] = {
            "input": row.input_cost_per_1k_tokens,
            "output": row.output_cost_per_1k_tokens,
        }


def compute_cost(
    model: Optional[str],
    tokens_in: int,
    tokens_out: int,
) -> Decimal:
    """Compute cost for a single event based on token counts and model pricing."""
    if not model:
        return Decimal("0")

    pricing = _pricing_cache.get(model.lower())
    if pricing is None:
        # Try fuzzy match (e.g. "gpt-4" matches "gpt-4-turbo")
        for key, val in _pricing_cache.items():
            if model.lower().startswith(key) or key.startswith(model.lower()):
                pricing = val
                break

    if pricing is None:
        # Unknown model — use a conservative default
        pricing = {"input": Decimal("0.01"), "output": Decimal("0.03")}

    input_cost = (Decimal(tokens_in) / Decimal("1000")) * pricing["input"]
    output_cost = (Decimal(tokens_out) / Decimal("1000")) * pricing["output"]
    return input_cost + output_cost


async def get_optimization_recommendations(
    db: AsyncSession, agent_id, workspace_id
) -> List[Dict[str, Any]]:
    """
    Analyze an agent's model usage and suggest cheaper alternatives.

    Logic: If >60% of calls use an expensive model (gpt-4, claude-3-opus)
    and the avg output length is <500 tokens, recommend a cheaper model.
    """
    from backend.models.agent import Agent

    result = await db.execute(
        select(
            Event.model,
            func.count(Event.id).label("call_count"),
            func.avg(Event.tokens_out).label("avg_tokens_out"),
            func.sum(Event.cost).label("total_cost"),
        )
        .where(Event.agent_id == agent_id)
        .group_by(Event.model)
    )
    rows = result.all()
    if not rows:
        return []

    total_calls = sum(r.call_count for r in rows)
    recommendations = []

    expensive_models = {"gpt-4", "gpt-4-turbo", "claude-3-opus", "claude-3.5-sonnet"}
    cheap_alternatives = {
        "gpt-4": "gpt-3.5-turbo",
        "gpt-4-turbo": "gpt-3.5-turbo",
        "claude-3-opus": "claude-3-haiku",
        "claude-3.5-sonnet": "claude-3-haiku",
    }

    for row in rows:
        model_name = (row.model or "").lower()
        if model_name in expensive_models:
            pct = (row.call_count / total_calls) * 100 if total_calls > 0 else 0
            if pct > 30 and (row.avg_tokens_out or 0) < 800:
                alt = cheap_alternatives.get(model_name, "gpt-3.5-turbo")
                alt_pricing = _pricing_cache.get(alt, {})
                if alt_pricing:
                    projected_cost = compute_cost(alt, 500, int(row.avg_tokens_out or 200))
                    current_cost_per_call = (
                        float(row.total_cost) / row.call_count if row.call_count > 0 else 0
                    )
                    savings_per_call = current_cost_per_call - float(projected_cost)
                    monthly_savings = savings_per_call * row.call_count * 30

                    recommendations.append({
                        "current_model": row.model,
                        "recommended_model": alt,
                        "current_monthly_cost": float(row.total_cost) * 30,
                        "projected_monthly_cost": float(projected_cost) * row.call_count * 30,
                        "savings": round(monthly_savings, 2),
                        "confidence": 0.85 if pct > 60 else 0.65,
                        "reason": (
                            f"{pct:.0f}% of calls use {row.model} with avg "
                            f"{row.avg_tokens_out:.0f} output tokens. "
                            f"{alt} could handle these at a fraction of the cost."
                        ),
                    })

    return recommendations
