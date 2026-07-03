"""
Retention risk scoring: Layer 3 execution for retention-risk-scan
(see .claude/skills/retention-risk-scan/SKILL.md).

Reference/example implementation. Fictional data only (context/client-book.md).
No live API calls, no credentials, no real Autoage scoring internals.

The stacked-signal rule here (no single signal triggers alone, at least two
must be active) is my own design, informed by the real Client-Retention
Signal Kit's "lead vs confirming signal" distinction described in the CM
scope this repo is modeled on. See the retention-risk-scan skill's "Adapted
from" note for the external pattern the health-tier structure itself draws on.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ClientSignals:
    client: str
    value_not_proved: bool  # lead signal: no one can state this cycle's outcome in one sentence
    champion_last_contact_days: int  # lead signal past CHAMPION_QUIET_THRESHOLD_DAYS
    performance_down_cycles: int = 0  # confirming signal only: consecutive cycles trending down


CHAMPION_QUIET_THRESHOLD_DAYS = 45  # directives/retention_risk.md; 30 was too noisy, see decisions-log 2026-03-11
PERFORMANCE_DRIFT_CYCLES = 2  # a single down cycle is noise, not drift


def score_retention_risk(signals: ClientSignals) -> dict:
    active = []
    if signals.value_not_proved:
        active.append("value_not_proved")
    if signals.champion_last_contact_days > CHAMPION_QUIET_THRESHOLD_DAYS:
        active.append("champion_quiet")
    if signals.performance_down_cycles >= PERFORMANCE_DRIFT_CYCLES:
        active.append("performance_drift")

    stacked = len(active) >= 2

    if stacked:
        tier, action = "RED", "draft save-play, escalate to client_facing_approval_gate"
    elif active:
        tier, action = "YELLOW", "raise watch-priority, no save-play yet"
    else:
        tier, action = "GREEN", "no action"

    return {
        "client": signals.client,
        "active_signals": active,
        "signal_count": len(active),
        "tier": tier,
        "action": action,
    }


if __name__ == "__main__":
    # Lumeo Skincare: all three signals stack, context/client-book.md.
    lumeo = ClientSignals(
        client="Lumeo Skincare",
        value_not_proved=True,
        champion_last_contact_days=47,
        performance_down_cycles=2,
    )
    print(score_retention_risk(lumeo))

    # Harmony Dental: a steady account, no active signals.
    harmony = ClientSignals(
        client="Harmony Dental",
        value_not_proved=False,
        champion_last_contact_days=12,
        performance_down_cycles=0,
    )
    print(score_retention_risk(harmony))
