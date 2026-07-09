---
name: workspace-provision
description: Stand up everything a newly signed client needs to start delivery, from the structured record handoff-intake produced: the client-book row (written through client-book-sync's single writer, never directly), an onboarding checklist derived from the deliverables actually sold (not a generic template), a dated task board, every missing-access gap surfaced as a flagged task rather than a blocker on the whole workspace, and a drafted intake email held for client-facing-approval-gate before it reaches the client. Run after handoff-intake hands off a signed client, or when asked to "provision the workspace," "stand up onboarding for [client]," "build the onboarding checklist," "set up the new client," or "what access are we still missing."
user_invocable: true
---

# Workspace Provision

Stage 2 of the lifecycle: the workspace gets built. This stage turns the structured record `handoff-intake` produced into the actual scaffolding a new account needs, the client-book row, the onboarding checklist, the task board, the missing-access flags, and the first intake email draft, in minutes instead of the half-day it took Maya by hand. The failure I'm designing against here is a specific one: a workspace that stalls in full because one login is missing. When onboarding is held hostage to a single unconfirmed credential, every other piece of setup that never needed that credential, the kickoff scheduling, the reporting cadence, the content-side tasks, loses days it didn't need to lose. This stage builds everything that isn't downstream of the gap now, and turns the gap itself into a tracked task, not a wall.

Adapted from OneWave AI's `claude-skills` repo (github.com/onewave-ai/claude-skills, 208 stars / 35 forks), the `onboarding-checklist` skill, verified directly against its `SKILL.md`. That skill's core mechanic is the one this stage reuses: generate a client onboarding checklist of phased tasks with ownership assignments, dependencies, and acceptance criteria, plus intake email templates, selected from per-engagement task banks and tailored to the services actually purchased rather than a generic template. Where I diverge from it, on purpose: OneWave's skill writes the finished checklist straight to disk and hands over its email templates ungated. Mine writes no record directly (the client-book row goes through `client-book-sync`'s single writer) and drafts the intake email only, holding it for `client-facing-approval-gate` before it reaches the client. Same checklist-from-real-scope engine, a stricter write-and-send discipline built around it, because in a hub that owns the client relationship, an ungated client email is the exact failure this repo exists to prevent. A lower-confidence secondary precedent for the kickoff-to-task-board mechanic is `automazeio/ccpm` (github.com/automazeio/ccpm, 8.2k stars), which decomposes a spec into a structured, parallelizable task board, but it's built for software project management, not client onboarding, so no content here is sourced from it.

## Operating Rules (read first)

- **Derive the checklist from the deliverables actually sold, never a generic template.** A wellness clinic that bought Google Ads plus an SEO retainer gets a checklist about those two things, not a stock 30-item "new client" list where half the items don't apply. A generic checklist is worse than none: it buries the three tasks that matter under twenty that don't, and the team stops trusting it by week two.
- **One missing input never blocks the whole workspace.** Everything that doesn't depend on the missing piece gets built now; the missing piece becomes a flagged task with an owner and a "blocked on client" state. This is the 2026-04-14 decision (`context/decisions-log.md`): holding the entire kickoff until every credential was confirmed once cost a client days of onboarding for one missing login. A flagged task is visible and chased; a workspace that silently doesn't exist yet is neither.
- **The client-book row is written through the single writer, never here.** This skill hands `client-book-sync` the fields and a reason; `apply_client_update()` does the write (`executions/client_book_writer.py`). No skill in this repo, including this one, edits the client book directly (`directives/client_book_sync.md`).
- **The intake email is drafted only.** This stage does not decide whether it's good enough to send. That decision belongs to `client-facing-approval-gate`, unconditionally, no matter how routine the email looks (`directives/workspace_provisioning.md`).
- **The hub provisions, it doesn't perform the craft.** This stage stands up the workspace and the tasks. It does not do the media buying, the SEO work, or the web build itself, those tasks get owners and route to the specialists or delivery staff.
- **Integrations are stated, not wired.** Every tool named below is what this would connect to in production. None of it is live in this repo.

## Intended Integrations (not live in this demo)

- **A project-management tool API** (Asana, ClickUp, or Notion) would hold the real task board, the checklist items created as assignable, dated cards with owners and dependencies. Here the board is illustrative markdown built against the fixture, not a live API write.
- **A shared-drive folder template** (Google Drive or SharePoint) would clone the standard client folder structure, contracts, reporting, creative, access log, into a new client folder at provisioning time. Not wired here.
- **A calendar API** (Google Calendar or Cal.com) would book the kickoff call and place the recurring reporting cadence on the owner's calendar. Here the kickoff and reporting dates are proposed on the checklist, not booked.
- **Playwright** would handle the portal and access actions that have no clean API: logging into a client portal or ad account to verify the credential actually works, or driving a provisioning UI to stand up a seat where the platform exposes no programmatic route. This is the direct answer to the missing-access failure mode this stage designs against (Step 5): a Playwright log-in check turns "access granted" from an assertion into a verified fact, and a failed check turns the flagged task from "waiting on the client" into "confirmed still broken." Access verification runs internally; anything Playwright would do that touches the client's own systems in a live build stays inside the gated, owner-approved path, never an unsupervised drive-through. Named as an intended integration, not run here.
- **`client-book-sync`** owns the actual row write. This skill produces the fields and the reason string; the write happens through the single writer downstream, not inline here.
- None of these are wired into this repo. This is a demonstration of the provisioning logic against `context/client-book.md`, not a live pipeline.

## Step 1: Read the Handoff-Intake Record

Take the structured record `handoff-intake` produced (`directives/handoff_intake.md`) and pull the four things provisioning is built from: the **scope**, the concrete **deliverables** list (the real list, not the marketing description of the service), the **key dates** (signed, kickoff if promised, any hard deadline), and the **access gaps** (every account or login the handoff implies Northbeam needs but doesn't yet have). If a field `handoff-intake` should have produced is missing, flag it as an open item and carry it forward, don't invent a value to make the workspace look complete.

## Step 2: Create the Client-Book Row Through the Single Writer

Hand `client-book-sync` the new row: `account_id` from the signed contract, `lifecycle_stage` = onboarding, `health` = new (unscored, retention scoring hasn't run yet), `owner` = the AM (Maya), and a `next_action`. The write goes through `apply_client_update(client, fields, reason, caller)` with a reason naming this stage. If that `account_id` already exists under a different client name, the writer blocks the write and raises for a human merge decision rather than duplicating or overwriting the row, that dedup guard is `client-book-sync`'s, and this stage relies on it rather than re-checking.

## Step 3: Build the Onboarding Checklist From the Deliverables

For each deliverable actually sold, generate its checklist section, phased: **access and setup** (what's needed before work can start), **kickoff** (the call, the shared understanding of scope and cadence), and **first delivery cycle** (the first report, the first campaign, the first content batch). Each item carries an owner and a target date derived from the kickoff and first-cycle dates in the record. A deliverable that wasn't sold gets no section. This is the OneWave `onboarding-checklist` mechanic, tailored to the real scope rather than a stock template.

## Step 4: Stand Up the Task Board

Turn every checklist item into a dated, assignable task. A task whose start depends on a missing input (Step 5) is still created, marked blocked, not omitted, so the work is visible and waiting rather than forgotten until someone notices it never happened. Tasks that require specialist craft (a Paid Ads build, an SEO audit) are created and owned by the specialist or delivery staff; this stage doesn't do that work, it schedules it.

## Step 5: Flag Missing Access as Tasks, Not a Blocker

Every access gap from the handoff record becomes a task on the new client-book row: an owner (Maya, who owns the client relationship and the chase), a "blocked on client" state, and a plain statement of what's needed and why. Where an access was claimed but touches a portal or ad account with no API to check against, a Playwright log-in verification (Intended Integrations) is what closes the loop: it confirms the credential works before the task is marked done, so a "sorted out" login that silently doesn't work is caught here instead of in week three. It does not stall the rest of the workspace. Everything not downstream of that specific gap, the folder, the kickoff scheduling, the reporting cadence, the deliverables that don't touch the missing account, gets built now. This is the whole point of the 2026-04-14 rule: one incomplete input shouldn't stall everything that doesn't need it.

## Step 6: Draft the Intake Email and Hand It to the Gate

Draft a first message to the client: confirm the scope and kickoff date, and request whatever access is still missing (the Step 5 flags, stated as a clear ask, not buried). Drafted only. It routes to `client-facing-approval-gate`, which is where the decision to send actually lives. This stage never sends the email itself and never treats "it's just a routine intake note" as a reason to skip the gate (`directives/client_facing_approval_gate.md`).

## Worked Example (fictional)

**Meridian Wellness Clinic** (`context/client-book.md`), just signed with Northbeam Studio. The handoff record `handoff-intake` produced: scope = Google Ads management plus a monthly SEO/content retainer; deliverables = Google Ads account build and management, monthly SEO content, monthly performance report; kickoff promised for the following week; **access gap = Google Ads account access not yet granted.**

**Step 2, the row.** Written through the single writer, mirroring `client_book_writer.py`'s own example exactly:

```
apply_client_update(
  "Meridian Wellness Clinic",
  {"account_id": "acct-meridian-001", "lifecycle_stage": "onboarding", "health": "new"},
  reason="handoff-intake completed, workspace-provision creating the client-book row",
  caller="workspace-provision",
)
```

Owner Maya, next action "run kickoff and unblock Google Ads access."

**Step 3-4, checklist and tasks.** One section per deliverable, phased. Google Ads: `[access]` obtain account access, `[kickoff]` confirm target locations and budget, `[cycle 1]` build campaign, launch, first-week check. SEO/content: `[kickoff]` agree content themes, `[cycle 1]` first content batch, on-page pass. Reporting: `[setup]` stand up the monthly report cadence. Each becomes a dated task owned by Maya, the Paid Ads specialist, or delivery.

**Step 5, the Google Ads gap.** This is the case the 2026-04-14 decision is about. The missing Google Ads access becomes one task, owned by Maya, state "blocked on client," ask: "Grant Northbeam's manager account access to the Google Ads account so campaign build can start." It blocks only the two Google Ads tasks that need the live account. The SEO/content kickoff, the content themes, the reporting cadence, the kickoff call, and the folder all get built now. Meridian gets a working onboarding workspace the same day, missing one credential, not no workspace for three days.

**Step 6, the intake email.** Drafted: confirms the Google Ads plus SEO/content scope and the kickoff date, and requests the Google Ads access in one clear ask. It does not send. It goes to `client-facing-approval-gate`, where Maya approves or edits it. Only after her approval does it reach Meridian.

## Rules

- Derive the checklist from the deliverables actually sold. A generic template that doesn't match the scope is worse than no checklist.
- One missing input never blocks the whole workspace. It becomes a flagged, owned task; everything not downstream of it gets built now (2026-04-14).
- The client-book row is written through `client-book-sync`'s single writer with a reason, never edited here directly.
- The intake email is drafted only. `client-facing-approval-gate` owns the decision to send it, unconditionally, however routine it looks.
- This stage provisions and schedules; it does not perform specialist craft. Those tasks get owners and route out.
- Flag what the handoff record is missing rather than inventing a value to make the workspace look complete.
