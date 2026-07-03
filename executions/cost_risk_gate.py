"""
Cost and risk gate: Layer 3 execution for cost-and-risk-guard
(see .claude/skills/cost-and-risk-guard/SKILL.md).

Reference/example implementation. Fictional data only (context/client-book.md).
No live API calls, no credentials.

Reuses the same cheap-check-before-expensive-step shape as
outbound-signal-os/executions/spend_gate.py, adapted here to gate on client
health tier instead of ICP tier: the right pattern for both systems.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class GateResult:
    client: str
    warrants_expensive_step: bool
    cache_hit: bool
    allowed: bool
    reason: str


def _cache_lookup(client: str, cache: dict, freshness_days: int, age_days: int) -> bool:
    return client in cache and age_days <= freshness_days


def check_cost_risk_gate(
    client: str,
    health_tier: str,
    cache: dict,
    age_days: int = 0,
    freshness_days: int = 7,
) -> GateResult:
    """
    Mirrors directives/cost_and_risk_guard.md: an expensive step (a fuller
    re-scan, a specialist's paid tool) only runs on an account that's actually
    flagged, and only if there's no fresh cached result already covering it.
    """
    warrants_expensive_step = health_tier in ("YELLOW", "RED")

    if not warrants_expensive_step:
        return GateResult(
            client=client,
            warrants_expensive_step=False,
            cache_hit=False,
            allowed=False,
            reason=f"{health_tier}: standard weekly cadence covers this account, "
            "no expensive step warranted.",
        )

    if _cache_lookup(client, cache, freshness_days, age_days):
        return GateResult(
            client=client,
            warrants_expensive_step=True,
            cache_hit=True,
            allowed=False,
            reason=f"Flagged, but cached result is {age_days}d old "
            f"(freshness window {freshness_days}d): reuse cache, skip re-spend.",
        )

    return GateResult(
        client=client,
        warrants_expensive_step=True,
        cache_hit=False,
        allowed=True,
        reason="Flagged, no fresh cache entry: expensive step allowed to run.",
    )


if __name__ == "__main__":
    cache = {"Apex Roofing": {"scanned_at": "2026-06-30"}}  # 3 days before the fixture's fictional "today" of 2026-07-03

    print(check_cost_risk_gate("Lumeo Skincare", "RED", cache))
    print(check_cost_risk_gate("Apex Roofing", "YELLOW", cache, age_days=3, freshness_days=7))
    print(check_cost_risk_gate("Harmony Dental", "GREEN", cache))
