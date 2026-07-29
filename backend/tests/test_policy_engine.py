import pytest
from backend.models.policy import Policy
from backend.services.policy_engine import check_event_against_policy

def test_no_policy_allowed():
    res = check_event_against_policy(None, [{"source": "db", "action": "read"}], [{"tool": "search"}], "gpt-4")
    assert res.allowed
    assert not res.shadow_only

def test_shadow_mode_violation():
    policy = Policy(
        name="shadow-test",
        is_active=True,
        enforcement_mode="shadow",
        allowed_models=["gpt-3.5"],
    )
    res = check_event_against_policy(policy, [], [], "gpt-4")
    assert not res.allowed
    assert res.shadow_only
    assert len(res.violations) == 1
    assert res.violations[0]["type"] == "model_violation"

def test_enforce_mode_violation():
    policy = Policy(
        name="enforce-test",
        is_active=True,
        enforcement_mode="enforce",
        allowed_tools=[{"name": "calculator"}],
    )
    res = check_event_against_policy(policy, [], [{"tool": "web_search", "action": "call"}], None)
    assert not res.allowed
    assert not res.shadow_only
    assert len(res.violations) == 1
    assert res.violations[0]["type"] == "tool_violation"
