# Workspace Provisioning

**Status:** Policy (Layer 1). Read by `.claude/skills/workspace-provision/SKILL.md`.
**Owner:** Client Management OS.

## Purpose

Stand up everything a new client needs to start getting delivery, from the structured record
`handoff_intake.md` produced, in minutes rather than the half-day this used to take by hand.

## What gets built

- **The client-book row**: the new account, written through `client_book_sync.md`, never as a
  standalone record this skill owns itself.
- **The onboarding checklist**: derived from the extracted deliverables, not a generic template
  applied regardless of what was actually sold.
- **The task board**: the checklist's items as assignable, dated tasks.
- **Missing-access flags**: every access gap from `handoff_intake.md`, surfaced as tasks with an
  owner and a "blocked on client" state, not buried in a notes field.
- **The intake email draft**: a first message to the client confirming scope and requesting
  whatever access is still missing. Drafted only. It crosses `client_facing_approval_gate.md`
  before it goes anywhere near the client.

## Partial-input handling

A client with one missing login still gets a workspace. Everything that doesn't depend on the
missing piece gets built now; the missing piece becomes a flagged task, not a blocker on
delivery starting. This system held the whole workspace hostage to one missing credential
early on and it cost every other client days of delay for one client's incomplete handoff. See
`context/decisions-log.md`, 2026-04-14.

## What this stage does not do

It does not decide whether the intake email is good enough to send. That decision belongs to
`client_facing_approval_gate.md`, unconditionally, regardless of how routine the email looks.
