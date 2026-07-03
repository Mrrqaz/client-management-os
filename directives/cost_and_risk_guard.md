# Cost And Risk Guard

**Status:** Policy (Layer 1). Read by `.claude/skills/cost-and-risk-guard/SKILL.md`.
**Owner:** Client Management OS.

## Purpose

Reporting pulls, retention scans, and enrichment calls cost real money and real API budget
across an entire client book. This directive is what keeps that spend proportional to what's
actually needed, the same discipline as the spend gate in my Outbound Signal OS repo, reused
here because it's the right pattern for both systems.

## The pre-check gate

Before any paid or expensive step runs (a fresh data pull, a fuller research pass on a flagged
account), a cheap deterministic check runs first: has anything changed since the last cached
result, and does this account's current state actually warrant the expense. If not, the
expensive step does not run, full stop.

## Caching

A result pulled within its defined freshness window is reused, not re-fetched. Only a cache
past that window, or a material change in the account's own signals, justifies paying for a
fresh pull.

## Escalation before expensive work, not after

Where a step would be unusually costly (an account-wide re-scan outside the normal cadence, a
specialist's paid tool), this stage flags it for a decision before spending, not after the
spend already happened and needs justifying.

## What this stage does not do

It does not decide what counts as "flagged" or "at risk", `retention_risk.md` decides that.
This stage only decides whether, given that state, the expensive path is worth taking right
now.
