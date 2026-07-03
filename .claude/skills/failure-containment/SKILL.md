---
name: failure-containment
description: The trust-closing control that decides what happens when THIS system, at any stage, fails to produce a trustworthy draft, a source won't load, two inputs conflict, an approval gets rejected mid-cycle. Logs the failure cleanly, retries only where the retry is genuinely safe (never a data-conflict), and escalates with a proposed fix where it isn't. Underneath that: never auto-send unverified output to a client, an absolute, cross-stage eligibility gate that sits in front of client-facing-approval-gate and holds any draft, from any stage, that can't be fully evidence-grounded. Does not detect anomalies in a client's own world (an ad account losing access, a tracking pixel breaking), that's retention-risk-scan's job end to end. Run when a source fails to load mid-cycle, when two inputs conflict, when an approval gets rejected, or when asked "what happens if it sends something wrong," "why did this draft stop instead of sending," or "retry or escalate this failure."
user_invocable: true
---

# Failure Containment

This is the trust-closing pillar of the whole hub. Every other skill here answers "can the
system do the work"; this one answers the highest-stakes objection a buyer of a system like
this actually has, "what if it sends something wrong." That objection is not a cost question
and it is not a scoring question, so it does not belong folded into `cost-and-risk-guard`
(which decides whether an expensive step is worth running before it runs). It is also not a
client-world-anomaly question, that's `retention-risk-scan`'s job in full (see the boundary
note below, this is the one thing worth being precise about). What earns this stage its own
policy is narrower and, I'd argue, more load-bearing: the moment any stage in this system,
not just one of them, cannot produce a draft it can actually stand behind, and the discipline
of containing that cleanly instead of quietly filling the gap with a guess.

Adapted from `wshobson/agents` (github.com/wshobson/agents, 37.5k stars, 4k forks, confirmed by
direct fetch): the `error-handling-patterns` skill for the retry-and-circuit-breaker logic
behind Step 2's safe-retry boundary (its SKILL.md names "Retry and circuit breaker patterns" as
its advanced pattern, verified against the file, though it stops at technical mechanics and
does not cover human escalation), and the `incident-runbook-templates` skill for the escalation
shape in Step 2, its escalation matrix (condition, recipient, contact method) plus structured
recovery actions is the "here's what broke, here's the mitigation" pattern this stage's own
escalations are drafted into.

The never-auto-send gate in Step 3 is my own design. No real external Claude Code skill
implementing exactly that mechanic turned up during research, and I would rather say that
plainly than dress up an incident-runbook template as something it isn't. The guardrail repos I
did find (`dwarvesf/claude-guardrails`, `rulebricks/claude-code-guardrails`, Sentinel AI) all
guard the security edge, secret scanning, prompt-injection defense, PII and dangerous-tool-call
blocking, not the "this client-facing draft lost a source, so it must stop rather than fill the
gap with a guess" edge. What I built composes the two verified failure-handling halves above
with the trust principle written into `directives/failure_containment.md`, a client-facing
draft is never allowed to reach a human as an unverified best guess, and turns that principle
into a hard eligibility gate in front of `client-facing-approval-gate`. That is a deliberate
architecture choice, and it is the one I would defend if asked why this repo has a tenth
control the original four-box diagram doesn't. Confidence: retry/circuit-breaker source
VERIFIED, escalation-matrix source VERIFIED, never-send-unverified gate as an external skill
NOT FOUND (own design).

## The boundary this skill does not cross

An anomaly in a client's own world, an ad account losing access, a tracking pixel breaking, a
KPI falling off a cliff, is detected and drafted into an escalation by `retention-risk-scan`,
end to end (`directives/retention_risk.md`; the diagram itself names "source errors" as stage
4's own concern, not this one's). This stage does not re-detect that class of problem and does
not draft that escalation. What lands here is different in kind: this system's own failure to
produce a trustworthy draft, from whichever stage hit it, reporting-drafter unable to trace a
claim, retention-risk-scan's own read blocked by a source that won't load, workspace-provision
missing a field it needed. The one place the two genuinely meet is Step 3's eligibility gate,
which applies to every client-facing draft in this repo regardless of which stage produced it,
including a `retention-risk-scan` escalation for an external anomaly.

## Operating Rules (read first)

- **Never auto-send unverified output to a client. This is absolute, with no exception.** If a
  client-facing draft, from any stage, carries a field that can't be evidence-grounded because
  a source failed or two inputs disagree, the draft stops. It does not go out with a best
  guess, an averaged number, a stale value from last cycle, or a "probably fine" fill. There is
  no low-stakes carve-out, a wrong small number in a client report costs the same trust as a
  wrong big one.
- **This stage does not detect client-world anomalies.** An ad account breaking, a pixel
  failing, a KPI cratering, that detection and its escalation belong to `retention-risk-scan`
  in full. This stage's own failures are about this system's process, not the client's systems.
- **Retry only a genuinely transient, safe-to-repeat failure. Never retry a data-conflict.** A
  fetch timeout or a rate-limit can be retried. Two sources reporting different numbers cannot,
  retrying just re-runs the same contradiction. That goes straight to escalation with both
  values shown.
- **A stopped draft names exactly what's missing.** Not "something failed." The specific field,
  the specific source that failed and how many times, or the two conflicting values. A human
  should be able to act on the escalation without re-diagnosing it.
- **Every incident and state change logs through the single client-book writer.** No skill
  keeps a private failure log. The lifecycle-state and health change that a failure triggers
  goes through `client-book-sync` (`executions/client_book_writer.py`), same as any other write.

## Intended Integrations (not live in this demo)

- **A retry/backoff library** (Tenacity, or a similar bounded-backoff-with-circuit-breaker
  helper) would run Step 2's transient-failure retries in production instead of the
  hand-described logic here. There is deliberately no failure-containment execution script in
  this repo, the retry mechanic is stated, not wired.
- **An alert channel** (Slack, PagerDuty, or email) would push an escalation or a
  circuit-broken failure to the human owner in the moment, so it doesn't sit unread in a log.
- None of these are wired into this repo. This skill demonstrates the containment logic against
  the fixtures in `context/client-book.md`, not a live monitoring pipeline.

## Step 1: Log the System's Own Failure

When any stage in this repo hits a failure that isn't a client-world anomaly, a source won't
load, two inputs conflict, an approval gets rejected mid-cycle, log it cleanly first: which
stage was running, what it was trying to do, and the raw failure. Classify it before reacting.
A transient fetch failure (timeout, rate-limit, a flaky API) and a structural failure (a
data-conflict, a rejected approval, a source that is simply gone) are different animals and
route differently at Step 2. Log the incident and any resulting health change through
`client-book-sync`, so the account's state reflects that a cycle was interrupted rather than
silently completing.

## Step 2: The Safe-Retry vs Escalate Boundary

Retry only when the failure is transient and the retry is genuinely safe to repeat: bounded
retries with backoff, then a circuit-break to escalation if it still fails. The boundary is the
failure's type, not how urgent it feels:

| Failure type | Retry? | What happens |
|---|---|---|
| Transient and idempotent (a fetch timed out, an API rate-limited, a flaky read) | Yes, capped with backoff | Success clears it. Repeated failure trips the circuit-breaker and becomes an escalation with a proposed fix. |
| Data-conflict (two sources give different numbers for the same field) | Never | Retrying re-runs the same disagreement. Escalate immediately, showing both values and their sources so a human decides which is right. |
| Structural (an approval rejected mid-cycle, a source gone, credentials revoked) | Never | Escalate with a proposed fix: re-scope the cycle, re-request access, or route the rejected item back to its owner. |
| Already produced a partial client-facing side effect | Never | A blind re-run risks a duplicate or a half-sent artifact. Escalate instead. |

The single most common mistake this boundary prevents: treating a data-conflict as if it were a
transient glitch and retrying it. A conflict is not noise that a second attempt clears, it is a
real disagreement in the inputs, and only a human resolves it. Where escalation is the outcome,
draft it in the fixed shape adapted from the `incident-runbook-templates` escalation matrix:
what broke, the evidence (which check failed and the last good state), the blast radius (what
downstream work is now blocked), and a proposed fix with an owner. That escalation is itself a
client- or team-facing artifact, so it advances to Step 3 next, never straight out the door.

## Step 3: The Never-Auto-Send Gate

This gate sits in front of `client-facing-approval-gate` and decides a different question. The
approval gate decides whether an already-grounded draft is good enough to send. This gate
decides whether the draft is even eligible to reach the approval gate at all, and it applies to
every client-facing draft in this repo, not just the ones produced by this stage's own Step 1
and Step 2. A `retention-risk-scan` escalation for a client-world anomaly passes through here
too. A draft is eligible only if every field in it is evidence-grounded. If a source failure or
a data-conflict left any field ungrounded, the draft is ineligible: it stops here and never
advances. The escalation that goes to the human instead names the exact gap, the field, the
failed source and retry count, or the two conflicting values. Grounded portions of the same
artifact can still be shown to the human, but the artifact does not ship to the client with the
gap filled by a guess. No exception.

## Worked Example (fictional)

**Harmony Dental, the system's own failure.** Harmony is normally the good-news half of the
weekly reporting pair (`reporting-drafter`). This cycle, an added incident: mid-report, the
analytics source feeding Harmony's conversion figure fails to load. A lazy system fills the
number from last week or estimates it. This stage does neither. Step 1 logs the failure,
naming `reporting-drafter` as the stage that hit it and the conversion figure as the field it
was trying to source, and classifies it transient. Step 2 retries with backoff, and it still
fails, tripping the circuit-breaker, which turns into an escalation: what broke (the analytics
source feeding Harmony's conversion figure), evidence (three failed pulls, last good pull the
prior Tuesday), blast radius (the conversion line of this week's report can't be built), and a
proposed fix (retry next cycle, or pull the figure manually if the client asks before then).
Step 3 holds the report draft ineligible: the grounded, genuinely-strong parts of Harmony's
report can be shown to Maya, but the report does not ship to the client with a fabricated
conversion number. The health change (this cycle's report is incomplete) logs through
`client-book-sync`. The report reaches `client-facing-approval-gate` only once the field is
genuinely grounded or Maya has explicitly decided to drop that line.

**Apex Roofing, contrast, not this skill's example.** Apex's Meta ad-account access drop
(`context/client-book.md`) is the other named incident in this repo, and it belongs entirely to
`retention-risk-scan`: that stage detects the anomaly and drafts the "here's what broke" note
itself. The one place this stage touches Apex's incident at all is Step 3, the same eligibility
gate every client-facing draft in this system passes through before `client-facing-approval-gate`,
whether it came from here or from `retention-risk-scan`.

## Rules

- Never auto-send unverified client-facing output, from any stage. Absolute, no exception, no
  low-stakes carve-out. A draft that can't be fully evidence-grounded stops before the approval
  gate, it does not advance with a guess.
- This stage does not detect or draft escalations for client-world anomalies (an ad account,
  a tracking pixel, a KPI). That's `retention-risk-scan`'s job end to end.
- Retry only genuinely transient, safe-to-repeat failures, bounded with backoff and a
  circuit-breaker. Never retry a data-conflict, a structural failure, or anything with a
  partial client-facing side effect.
- A stopped draft or an escalation names the exact gap: the field, the failed source and retry
  count, or the two conflicting values. Never "something broke."
- The Step 3 eligibility gate is universal: it applies to every client-facing draft in this
  system, whichever stage produced it, not only the failures this stage itself logs.
- Every incident and resulting state change logs through the single `client-book-sync` writer,
  never a private failure note.
