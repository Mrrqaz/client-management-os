# Handoff Intake

**Status:** Policy (Layer 1). Read by `.claude/skills/handoff-intake/SKILL.md`.
**Owner:** Client Management OS.

## Purpose

Turn the messy post-sale handoff (a signed contract, scattered scope notes, an unclear list of
what access Northbeam actually has) into a structured record before anything else in the
lifecycle can start. Everything downstream, the workspace, the first report, the retention
baseline, reads from what this stage extracts.

## What gets extracted

- **Scope**: what was actually sold, in the client's own words where the contract is vague.
- **Key dates**: signed date, kickoff date if one was promised, any hard deadlines already
  mentioned in the handoff thread.
- **Deliverables**: the concrete list, not the marketing description of the service.
- **Access gaps**: every account, login, or permission the handoff packet implies Northbeam
  needs but doesn't yet have. This is the single most common failure mode in a real handoff:
  something always gets missed, and finding it now is cheaper than finding it in week three.

## The messy-input rule

The handoff packet is never clean: a contract PDF, a sales-call summary, an email thread, in no
consistent order. This stage does not wait for a clean input. It extracts what it can, flags
what's ambiguous instead of guessing, and hands ambiguity to `workspace-provision` as an
explicit flagged item rather than resolving it silently.

## What this stage does not do

It does not create the workspace, the task board, or the intake email draft. It only produces
the structured record those get built from. See `workspace_provisioning.md` for what happens
next, including why a missing access gap flags a task instead of blocking the whole workspace
(`context/decisions-log.md`, 2026-04-14).
