"""
Single-writer client-book update: Layer 3 execution for client-book-sync
(see .claude/skills/client-book-sync/SKILL.md).

Reference/example implementation. Fictional data only (context/client-book.md).
No live database connection: `CLIENT_BOOK` is an in-memory stand-in.

The single-writer-with-reason-code pattern here is the same design as
outbound-signal-os/executions/lead_record_writer.py, reused here because a
client account needs exactly the same guarantee a lead record does: one
write path, every change explained. The dedup-on-stable-identifier half
draws on TomGranot/hubspot-admin-skills' dedup pattern, the same source my
Outbound Signal OS repo cites for the equivalent mechanic there.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone


CLIENT_BOOK: dict[str, dict] = {}
AUDIT_LOG: list[dict] = []


def find_existing(account_id: str) -> str | None:
    """Dedup on the signed contract's account ID, never on the client's
    display name: two clients can share a similar name, and one client can
    get renamed mid-relationship (see directives/client_book_sync.md)."""
    for client, record in CLIENT_BOOK.items():
        if record.get("account_id") == account_id:
            return client
    return None


def apply_client_update(client: str, fields: dict, reason: str, caller: str) -> dict:
    """The single write path. No skill in this repo edits CLIENT_BOOK directly:
    every update, from every stage, goes through this function."""
    existing = find_existing(fields.get("account_id", ""))
    if existing and existing != client:
        raise ValueError(
            f"Account ID match found for an existing record ({existing}) under "
            f"a different client name ({client}): flag for a human merge "
            "decision, do not auto-merge on a fuzzy name match."
        )

    record = CLIENT_BOOK.setdefault(client, {})
    before = dict(record)
    record.update(fields)

    AUDIT_LOG.append(
        {
            "client": client,
            "caller": caller,
            "reason": reason,
            "before": before,
            "after": dict(record),
            "at": datetime.now(timezone.utc).isoformat(),
        }
    )
    return record


if __name__ == "__main__":
    apply_client_update(
        "Meridian Wellness Clinic",
        {"account_id": "acct-meridian-001", "lifecycle_stage": "onboarding", "health": "new"},
        reason="handoff-intake completed, workspace-provision creating the client-book row",
        caller="workspace-provision",
    )
    apply_client_update(
        "Lumeo Skincare",
        {"account_id": "acct-lumeo-004", "lifecycle_stage": "at-risk", "health": "red"},
        reason="retention-risk-scan: value_not_proved + champion_quiet + performance_drift stacked",
        caller="retention-risk-scan",
    )

    try:
        apply_client_update(
            "Lumeo Skincare Ltd",
            {"account_id": "acct-lumeo-004"},
            reason="duplicate row attempt from a re-imported roster export",
            caller="handoff-intake",
        )
    except ValueError as e:
        print(f"Blocked as designed: {e}")

    print(json.dumps(AUDIT_LOG, indent=2))
