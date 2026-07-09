---
name: client-book-sync
description: Keep one record per client account instead of five skills each keeping their own drifting shadow copy of where an account stands. Dedupe every account on the signed contract's stable account ID (never the display name), route every field update through one reason-coded writer function, and make sure every row always carries lifecycle stage, health, owner, next action, and the reasons behind them. Not a single pipeline stage, every other skill in this repo reads and writes client state through this one. Run it whenever a new account is about to enter the book, before any skill writes a field update, when a collision needs checking, or when asked to "update the client book," "why does this client have two rows," "is this account already in the book," or "who owns this account now."
user_invocable: true
---

# Client Book Sync

Five skills each touch a client's state. `handoff-intake` sets the stage when the account signs, `workspace-provision` stands up the row, `reporting-drafter` reads it every week, `retention-risk-scan` flips its health, `approval-pack-assembler` reads that health back out. If each of those keeps its own copy of where the account stands, they drift apart quietly, for weeks, until nobody can say what's actually true about a client: one skill thinks Lumeo is healthy and active, another already flagged it at-risk, and the weekly report goes out cheerful while the account is halfway out the door. This skill exists to make that drift structurally impossible, not to reconcile it after the fact.

Adapted from `TomGranot/hubspot-admin-skills` (github.com/TomGranot/hubspot-admin-skills, 49 stars, 32 skills, confirmed by direct fetch): `merge-duplicate-companies` for the "match on a stable identifier, fuzzy name match is never enough to auto-merge" rule, applied here to accounts instead of companies; and the `before.py` audit-before-action pattern its suppression skills (`suppress-global-unsubscribes`, `suppress-hard-bounced`) share, where the record's state is snapshotted before a change so a human can see what a write did.

The single-writer, reason-coded update function in Step 2 is my own design. No real external Claude Code skill implementing exactly that mechanic turned up during research, and I'd rather say that plainly than dress TomGranot's pattern up as something it isn't. What TomGranot does is audit *around* an action: snapshot the record before and after, export a CSV, so a human can review what a merge did afterward. What I built moves the snapshot to the gate itself: every write goes through one function that logs why *before* it happens, so there's nothing to reconstruct later. That's a deliberate architecture choice, and it's the one I'd defend if asked why the state layer of this system looks the way it does.

## Operating Rules (read first)

- **The account ID is the only dedup key.** Every client is keyed on the signed contract's account ID (`acct-lumeo-004`), never on the display name. Two clients with similar names ("Lumeo Skincare" and "Lumeo Skincare Ltd") never collapse into one row, and one client renamed mid-relationship never splits into two. Name-string matching has a real false-positive rate; keying on it trades one data problem for a worse one.
- **No skill in this repo edits a client field directly.** Every update, from every stage, goes through `apply_client_update()` in `executions/client_book_writer.py` and carries a reason string naming which skill made the change and why. That reason isn't decoration, it's the only thing that makes a health flip auditable after the fact. A green-to-red flip with no logged reason isn't an update, it's a bug.
- **A collision is flagged for a human, never auto-merged.** When an update would create a second row for an account ID that already exists under a different client name, the writer rejects it and raises. It does not guess which name is correct, does not silently overwrite the older row, and does not fuse the two on a name match. A human makes the merge call.
- **Every row carries five things or it's incomplete.** Lifecycle stage, health, owner, next action, and the reasons behind the current stage and health. A row missing any of these is incomplete, not just sparse, and this stage's hygiene signal reflects that.
- **This stage doesn't decide the health score, it enforces how it's written.** `retention-risk-scan` decides whether Lumeo is red. This stage only guarantees that whatever gets decided is written once, correctly, with a reason and a caller attached.
- **The `caller` argument names a real skill, not a generic label.** `workspace-provision`, `retention-risk-scan`, `reporting-drafter`, `billing-signal-watch`, whichever skill actually made the call. A vague caller like `"system"` defeats the entire point of the audit log, which is to answer "which skill changed this account's state, and why" without guessing.

## Intended Integrations (not live in this demo)

- **GoHighLevel** (the agency's CRM / pipeline / system of record, or an equivalent structured backend such as a NocoDB- or Airtable-style database) would replace the in-memory `CLIENT_BOOK` dict in `executions/client_book_writer.py` as the real store. `apply_client_update()` would run as a GoHighLevel contact/opportunity write instead of a dict mutation, but the gate stays identical: account-ID dedup first, one writer, mandatory reason. That's the whole point of putting the pattern in a standalone function instead of inline in each calling skill.
- **n8n** would be the trigger/orchestration layer around this state store: it fires the scheduled hygiene sweep of the book on a cadence (surfacing incomplete rows, missing owner/next-action/reason, and stale accounts as a punchlist instead of waiting for someone to notice by hand), and it carries the cross-skill triggers that read and write state through here, a contract-signed event firing `handoff-intake`, an approval firing the `approval-pack-assembler` fan-out, a `cost-and-risk-guard` gate result firing a re-scan. n8n wires the events between skills; the single-writer gate below still owns every actual field write. Named as an intended integration, not run here.
- **A Slack alert** (fired by that n8n layer) would fire the moment a collision gets blocked pending a human merge decision, so the flag doesn't sit unread in a log while two rows for the same account quietly diverge.
- None of these are wired into this repo. The steps below run against the fixture roster in `context/client-book.md` and the in-memory dict in `client_book_writer.py`. The gate logic is what this skill demonstrates, not the storage layer underneath it.

## Step 1: Dedup Check on Account ID

Before an account enters the book or any update lands, take the update's account ID and check it against every existing row via `find_existing(account_id)`.

- **Account ID matches an existing row under the same client name:** this is an update to that account, not a new one. Route it to Step 2.
- **Account ID matches an existing row under a different client name:** this is a collision. Block it (Step 4). Do not guess which name is right and do not overwrite the existing row.
- **No account ID match:** genuinely a new account. Proceed to Step 2 as the first write that creates its row.

I never dedup on the display name. A name-only resemblance ("Lumeo Skincare" vs. "Lumeo Skincare Ltd") is exactly the case that must not auto-collapse, and keying on the stable account ID is what prevents it.

## Step 2: Route Every Field Update Through the Single Writer

Every field write, whether it's the first write that creates an account's row or the fortieth update to one already in the book, goes through `apply_client_update(client, fields, reason, caller)`. It re-runs the Step 1 account-ID check, merges the new fields into the row, and appends a before/after snapshot plus the reason and caller to `AUDIT_LOG`. If two skills disagree about a field, the audit log shows exactly which call won and why, instead of a silent overwrite nobody can trace. No skill in this repo writes to `CLIENT_BOOK` any other way. If a skill elsewhere appears to edit a client field directly, that's a bug in that skill, not a valid shortcut.

## Step 3: What a Row Always Carries

A complete row carries five things: **lifecycle stage** (onboarding / active / at-risk / offboarding), **health** (green / yellow / red, or new/unscored before the first scan), **owner**, **next action**, and the **reasons** behind the current stage and health. The reasons are the part that makes the row worth trusting: "red because value_not_proved + champion_quiet + performance_drift stacked" is a state another skill can act on; a bare "red" is not. A row missing owner, next action, or a reason is incomplete, and the hygiene sweep in Intended Integrations is what would catch it.

## Step 4: Handling a Collision

When Step 1 finds the account ID already present under a different client name, `apply_client_update()` raises before writing anything. Nothing in the existing row changes. The collision is surfaced immediately, with the caller and reason that triggered it, and queued for a human merge decision, one person deciding whether "Lumeo Skincare Ltd" and "Lumeo Skincare" are the same account or two genuinely different ones. The system never makes that call itself, because auto-merging on a name match is exactly how you fuse two different clients into one and lose one of them.

## Worked Example (fictional)

Runs `executions/client_book_writer.py`'s `__main__` block exactly, against the fixture roster in `context/client-book.md`.

Two clean writes land first, each creating a row and logging its caller and reason:

1. `apply_client_update("Meridian Wellness Clinic", {account_id: "acct-meridian-001", lifecycle_stage: "onboarding", health: "new"}, reason="handoff-intake completed, workspace-provision creating the client-book row", caller="workspace-provision")`
2. `apply_client_update("Lumeo Skincare", {account_id: "acct-lumeo-004", lifecycle_stage: "at-risk", health: "red"}, reason="retention-risk-scan: value_not_proved + champion_quiet + performance_drift stacked", caller="retention-risk-scan")`

Then a re-imported roster export tries to write **"Lumeo Skincare Ltd"** with account ID `acct-lumeo-004`, the same ID already on file under "Lumeo Skincare". Step 1 catches it: account-ID match, different client name. The writer raises before touching anything:

```
Blocked as designed: Account ID match found for an existing record (Lumeo Skincare)
under a different client name (Lumeo Skincare Ltd): flag for a human merge
decision, do not auto-merge on a fuzzy name match.
```

Reported per Step 4, immediately: one blocked collision, caller `handoff-intake`, reason "duplicate row attempt from a re-imported roster export," queued for a human merge decision. Lumeo Skincare's own row is untouched, the re-imported export never overwrote it, and Meridian's row is unaffected. The audit log holds both clean writes with their before/after snapshots, so anyone can see who set each account's state and why.

## Rules

- Account ID is the only dedup key. A name-only match always routes to a human decision, no exceptions.
- No field write bypasses `apply_client_update()`. Every call carries a reason and a caller, or it doesn't happen.
- A collision is blocked and flagged, never auto-merged. The system doesn't decide whether two similar names are one account.
- Every row carries lifecycle stage, health, owner, next action, and reasons. A row missing any of them is incomplete.
- This stage enforces how state is written, it doesn't decide what the state should be. `retention-risk-scan` owns the health call; this stage owns the write.
- This skill is infrastructure other skills call, not a stage that runs once. If a skill elsewhere writes a client field directly, that's the bug.
