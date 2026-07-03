# Learning Loop

**Status:** Policy (Layer 1). Read by `.claude/skills/learning-loop/SKILL.md`.
**Owner:** Client Management OS.

## Purpose

Every approval, rejection, and outcome this system produces is evidence about what's actually
working. This directive is what turns that evidence into better drafts next cycle instead of
letting the same mistake repeat quietly, client after client.

## What gets tracked

- **Approval and rejection patterns**: which kinds of drafts Maya approves as-is, which she
  edits before approving, and which she rejects outright, with her stated reason.
- **Save-play outcomes**: did the account recover after a save-play was sent, stay flat, or
  still churn. This is the only honest measure of whether the signal stack in
  `retention_risk.md` is actually predictive, not just plausible-sounding.
- **Escalation outcomes**: did the proposed fix in an escalation actually resolve the issue.

## The pattern log, not a raw event dump

Outcomes get compressed into a reusable pattern log: "save-plays that lead with the
outcome-recap, before the re-engagement note, get approved without edits more often than the
reverse order" is a pattern worth keeping. A raw list of every send and its outcome is not, on
its own, something the drafting stages can act on.

## Promotion requires a human decision

A pattern earns enough evidence to change how a stage drafts by default only after a human
reviews it and decides to promote it. This loop does not silently rewrite `reporting.md` or
`retention_risk.md`'s drafting behavior on its own accumulated evidence; it proposes the change
and waits.

## What this stage does not do

It does not draft anything itself, and it does not touch a live client account. It reads
outcomes that already happened and produces a pattern log the drafting stages consult.
