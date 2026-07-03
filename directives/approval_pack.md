# Approval Pack

**Status:** Policy (Layer 1). Read by `.claude/skills/approval-pack-assembler/SKILL.md`.
**Owner:** Client Management OS.

## Purpose

Once Maya approves a draft, whatever it was (an intake email, a weekly update, a save-play, an
escalation), this stage is what turns that single approved item into everything that actually
needs to happen next: the client-facing message goes out through the right channel, the
specialist hand-off note reaches the right agent, the client-book row updates, and the
recurring pack (weekly or monthly, depending on the client's cadence) picks it up.

## What "approved" unlocks, and what it doesn't

Approval on one draft authorizes sending that draft, on the channel it was drafted for. It does
not authorize a broader action the draft didn't explicitly cover: an approved save-play email
does not also authorize a media-spend change, even if the save-play mentions performance drift.
That authorization, if it's ever given, comes from the specialist's own approval gate, not this
one.

## The recurring pack

Every approved output rolls into the client's weekly or monthly CM pack: a running record of
what moved, what's pending, and what was escalated, per account. The pack is assembled from
what already happened this cycle, not written fresh; this stage is a compiler, not an author.

## Run notes

Every pack carries run notes: what fired, what was approved, what was rejected and why, what's
still pending. A rejected draft is not deleted, it's logged with Maya's reason, because a
pattern of rejections on the same kind of draft is exactly the input `learning_loop.md` needs.

## What this stage does not do

It does not draft the original content. That's `reporting.md`, `retention_risk.md`, or
`workspace_provisioning.md`, depending on what's being packed. It does not decide whether the
draft was good enough to approve in the first place, that decision already happened at
`client_facing_approval_gate.md` before this stage ever runs.
