# Client Book Sync

**Status:** Policy (Layer 1). Read by `.claude/skills/client-book-sync/SKILL.md`.
**Owner:** Client Management OS.

## Purpose

Every skill in this system reads and writes client state: lifecycle stage, health, owner, next
action. This directive is what keeps that state as one record per client instead of five skills
each keeping their own shadow copy that quietly drifts out of sync with the others.

## The single-writer rule

Every field update to a client-book row goes through one writer function
(`executions/client_book_writer.py`), never a direct field edit from inside another skill. Every
update carries a reason: what changed, which skill changed it, and why. A health flip from
green to red without a logged reason is not a valid update, it's a bug.

## What a row always carries

Lifecycle stage (onboarding / active / at-risk / offboarding), health (green / yellow / red),
owner, next action, and the reasons behind the current health and stage. A row missing any of
these fields is incomplete, not just sparse, and this stage's own hygiene score reflects that.

## Dedup

Every client is keyed on a stable identifier (the signed contract's account ID, not a name
string). Two clients with similar names never collapse into one row, and one client renamed
mid-relationship never becomes two rows. Where an update would create a second row for an
identifier that already exists, this stage rejects the write and flags the collision instead of
silently overwriting or duplicating.

## What this stage does not do

It does not decide what the health score should be, `retention_risk.md` decides that. It only
enforces that whatever gets decided is written once, correctly, with a reason.
