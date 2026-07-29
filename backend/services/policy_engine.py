"""
Policy Engine — real-time security scope enforcement.

Checks every incoming event against the agent's assigned policy
and blocks out-of-scope data access, tool usage, or model usage.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from backend.models.policy import Policy


class PolicyCheckResult:
    """Result of a policy check."""

    def __init__(
        self,
        allowed: bool,
        violations: Optional[List[Dict[str, Any]]] = None,
        shadow_only: bool = False,
    ):
        self.allowed = allowed
        self.violations = violations or []
        self.shadow_only = shadow_only

    @property
    def violation_summary(self) -> str:
        if not self.violations:
            return ""
        parts = []
        for v in self.violations:
            parts.append(f"{v['type']}: {v['detail']}")
        return "; ".join(parts)


def check_event_against_policy(
    policy: Optional[Policy],
    data_accessed: List[Dict[str, Any]],
    tool_calls: List[Dict[str, Any]],
    model: Optional[str],
) -> PolicyCheckResult:
    """
    Evaluate an event's data access, tool calls, and model usage
    against the agent's declared policy.

    Returns PolicyCheckResult with allowed=False if any violation detected.
    """
    if policy is None or not policy.is_active:
        # No policy → everything allowed (agent is unscoped)
        return PolicyCheckResult(allowed=True)

    violations: List[Dict[str, Any]] = []

    # ── Check data sources ───────────────────────
    allowed_ds_names = {
        ds.get("name", "").lower()
        for ds in (policy.allowed_data_sources or [])
    }

    for access in data_accessed:
        source_name = access.get("source", "").lower()
        if source_name and source_name not in allowed_ds_names:
            violations.append({
                "type": "data_source_violation",
                "detail": f"Accessed '{access.get('source')}' which is not in policy "
                          f"'{policy.name}' allowed sources: {list(allowed_ds_names)}",
                "resource": access.get("source", "unknown"),
                "action": access.get("action", "unknown"),
            })
        else:
            # Check access level (read vs write)
            allowed_level = _get_access_level(policy.allowed_data_sources, source_name)
            action = access.get("action", "read").lower()
            if action == "write" and allowed_level == "read":
                violations.append({
                    "type": "data_source_access_level_violation",
                    "detail": f"Attempted write to '{access.get('source')}' "
                              f"but policy only allows read access",
                    "resource": access.get("source", "unknown"),
                    "action": action,
                })

    # ── Check tools ──────────────────────────────
    allowed_tool_names = {
        t.get("name", "").lower()
        for t in (policy.allowed_tools or [])
    }

    for call in tool_calls:
        tool_name = call.get("tool", "").lower()
        if tool_name and tool_name not in allowed_tool_names:
            violations.append({
                "type": "tool_violation",
                "detail": f"Called tool '{call.get('tool')}' which is not in policy "
                          f"'{policy.name}' allowed tools: {list(allowed_tool_names)}",
                "resource": call.get("tool", "unknown"),
                "action": call.get("action", "unknown"),
            })

    # ── Check model ──────────────────────────────
    allowed_models = [m.lower() for m in (policy.allowed_models or [])]
    if model and allowed_models and model.lower() not in allowed_models:
        violations.append({
            "type": "model_violation",
            "detail": f"Used model '{model}' which is not in policy "
                      f"'{policy.name}' allowed models: {allowed_models}",
            "resource": model,
            "action": "inference",
        })

    return PolicyCheckResult(
        allowed=len(violations) == 0,
        violations=violations,
        shadow_only=(policy.enforcement_mode == "shadow") if policy else False,
    )


def _get_access_level(
    allowed_sources: List[Dict[str, Any]], source_name: str
) -> str:
    """Look up the access level for a given source in the policy."""
    for ds in (allowed_sources or []):
        if ds.get("name", "").lower() == source_name:
            return ds.get("access_level", "read_write").lower()
    return "blocked"
