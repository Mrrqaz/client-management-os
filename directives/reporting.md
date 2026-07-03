# Reporting

**Status:** Policy (Layer 1). Read by `.claude/skills/reporting-drafter/SKILL.md`.
**Owner:** Client Management OS.

## Purpose

Turn the weekly reporting grind, pulling sources, writing the client note, once per client,
every week, into a drafting job instead of an hour of manual writing per account.

## What gets pulled

Staged inputs for the reporting cycle: campaign/delivery metrics, task-board completions, and
anything logged against the client since the last report. Only sources already scoped for this
client are read; this stage does not go looking for data outside what the client relationship
actually has connected.

## Draft structure

Every client draft states, in this order: what happened this cycle, what result it produced,
what's blocked or at risk, and what happens next cycle. A claim in the draft without a source
behind it does not go in the draft; if a number can't be traced to a pulled input, the draft
says so explicitly rather than smoothing over the gap.

## Wins and blockers get named as what they are

A cycle with a real result (Harmony Dental beating a seasonal target) gets stated plainly, not
hedged into vagueness. A cycle with a real blocker (Apex Roofing's stalled creative approval)
gets named plainly too, including whose court it's in. Softening a blocker into "on track" is a
worse failure than reporting a slow week honestly.

## The internal-vs-client split

An internal Slack summary of the week posts on its own; nothing there is client-facing. The
client-facing update, the version Northbeam's client actually reads, is a different draft with
different tone, and it does not skip `client_facing_approval_gate.md` just because the internal
version already posted.

## What this stage does not do

It does not decide the account is slipping. A run of reports with recurring blockers is a
signal for `retention_risk.md` to pick up, not a call this stage makes on its own.
