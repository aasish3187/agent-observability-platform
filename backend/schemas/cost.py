"""
Pydantic schemas for Cost analytics.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel


class CostOverview(BaseModel):
    total_cost: float
    daily_avg: float
    peak_day: Optional[str]
    peak_cost: float
    change_percent: float      # vs previous period


class CostByAgent(BaseModel):
    agent_id: UUID
    agent_name: str
    total_cost: float
    percentage: float
    call_count: int
    cost_per_call: float


class CostByModel(BaseModel):
    model_name: str
    total_cost: float
    percentage: float
    token_count: int


class CostByTeam(BaseModel):
    team_name: str
    total_cost: float
    percentage: float


class CostTrendPoint(BaseModel):
    date: str
    cost: float
    breakdown: Optional[Dict[str, float]] = None  # {model: cost}


class CostRecommendation(BaseModel):
    agent_id: UUID
    agent_name: str
    current_model: str
    recommended_model: str
    current_monthly_cost: float
    projected_monthly_cost: float
    savings: float
    confidence: float
    reason: str


class CostForecast(BaseModel):
    current_month_cost: float
    projected_no_change: float
    projected_with_optimizations: float
    savings_potential: float
    scenarios: List[Dict[str, Any]]


class ModelPricingOut(BaseModel):
    id: UUID
    model_name: str
    provider: str
    input_cost_per_1k_tokens: float
    output_cost_per_1k_tokens: float
    effective_date: datetime

    model_config = {"from_attributes": True}


class ModelPricingUpdate(BaseModel):
    input_cost_per_1k_tokens: Optional[float] = None
    output_cost_per_1k_tokens: Optional[float] = None
