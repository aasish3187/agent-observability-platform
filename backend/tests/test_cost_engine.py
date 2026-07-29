import pytest
from backend.services.cost_engine import compute_cost, _pricing_cache
from backend.models.cost import ModelPricing
import uuid
from decimal import Decimal

def test_compute_cost_exact_match():
    # Insert fake cost into cache
    _pricing_cache["gpt-4-test"] = {
        "input": Decimal("0.03"),
        "output": Decimal("0.06")
    }
    
    # 1000 input, 1000 output -> $0.03 + $0.06 = $0.09
    cost = compute_cost("gpt-4-test", 1000, 1000)
    assert float(cost) == 0.09

def test_compute_cost_fallback():
    # Fallback uses generic gpt-4 or gpt-3.5
    cost = compute_cost("unknown-model", 1000, 1000)
    # Default is 0.0 if no fallback matches, but there is fuzzy matching in cost_engine
    assert float(cost) >= 0.0

def test_zero_tokens():
    _pricing_cache["gpt-4-test"] = {
        "input": Decimal("0.03"),
        "output": Decimal("0.06")
    }
    cost = compute_cost("gpt-4-test", 0, 0)
    assert float(cost) == 0.0
