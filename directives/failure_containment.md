# Failure Containment

**Status:** Policy (Layer 1). Read by `.claude/skills/failure-containment/SKILL.md`.
**Owner:** Client Management OS.

## Purpose

Things break in a client's world, and things break inside this system too. This directive is
the trust-closing pillar of the whole hub: it answers the highest-stakes objection a buyer of
a system like this actually has, "what if it sends something wrong."

## Two kinds of failure, only one belongs here

- **A fire in the client's world**: an ad account loses access, a tracking pixel breaks, a KPI
  falls off a cliff. This is `retention_risk.md`'s job, not this stage's: the diagram names
  "watches health, source errors, and quiet champions, then stages a save-play or escalation"
  as stage 4's own responsibility, and `retention-risk-scan` detects the anomaly and drafts
  that escalation itself. This stage does not duplicate that detection.
- **The system's own failure**: any stage's own inability to produce a trustworthy draft, a
  source won't load, two inputs conflict, an approval gets rejected mid-cycle. This is what
  lands here, from whichever stage hit it. This stage logs it cleanly, retries where the retry
  is genuinely safe (a transient fetch failure, not a data-conflict), and escalates with a
  proposed fix where it isn't.

Underneath both, one hard rule, and this is where this stage's authority is genuinely
universal regardless of which stage produced the draft: **never auto-send unverified output to
a client.** If a draft, from any stage, carries a field that can't be evidence-grounded because
a source didn't load or two inputs disagree, the draft does not go out anyway with a best guess
filled in. It stops here, before it ever reaches `client_facing_approval_gate.md`, and a human
sees exactly what's missing.

## Why this isn't folded into cost_and_risk_guard.md

That directive decides whether an expensive step is worth running before it runs. This one
governs what happens when something has already gone wrong, mid-run or after a source failed,
which is a different moment and a different failure mode. Keeping them separate keeps the
"should I spend on this" question distinct from the "something just broke, now what" question.

## What this stage does not do

It does not detect or draft an escalation for an anomaly in the client's own world, that
detection and drafting is `retention_risk.md`'s job end to end, including deciding whether the
anomaly is a retention risk or an operational one. What reaches this stage instead is any
stage's own failure to produce a groundable draft. It does not send anything itself, that's
`client_facing_approval_gate.md`.
