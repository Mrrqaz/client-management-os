# Retention Risk

**Status:** Policy (Layer 1). Read by `.claude/skills/retention-risk-scan/SKILL.md`.
**Owner:** Client Management OS.

## Purpose

Catch a client quietly slipping before the cancellation call, not after. Agencies watch
performance dashboards; the accounts that churn usually look fine on the dashboard right up
until they don't. This directive is what watches the relationship, not just the metrics.

## The signal stack

No single signal triggers a save-play on its own. This stage scores three categories and
requires at least two to stack before an account flips red:

- **Value not proved**: work is fine, but no one, on either side, can state the business
  outcome in one sentence this cycle. The lead signal, and the one most often missed.
- **Champion goes quiet as a person**: last genuine one-to-one contact past the 45-day
  threshold (see `context/decisions-log.md`, 2026-03-11, for why 30 days was too noisy).
- **Performance drift**: a confirming, lagging signal (ROAS, delivery metrics trending down for
  two cycles running), never the trigger on its own, because it shows up only after the
  relationship has already started to erode.

## Two kinds of risk, one stage

This stage watches both relationship-health signals (above) and source/data anomalies in the
client's own systems (an ad account losing access, a tracking pixel breaking). Both produce a
draft: relationship risk drafts a save-play, an operational anomaly drafts a "here's what
broke, here's what I'd do" escalation. Neither auto-sends; both cross
`client_facing_approval_gate.md`.

A third, commercial-distress track rides alongside these but is detected by
`billing_signal_watch.md`, not scored here: a Stripe failed/declined payment, a downgrade, or an
involuntary-churn event. When `billing-signal-watch` hands one over, this stage drafts it as its
own escalation, the same shape as an operational anomaly, and never folds it into the relationship
signal stack. A billing signal never silently flips the relationship tier.

## The hub boundary

When the drift is in a specialist's territory (media performance is a Paid Ads problem, not a
relationship problem), this stage names the drift and drafts the hand-off note to that
specialist. It does not propose a fix inside a domain it isn't scoped for. See
`context/decisions-log.md`, 2026-04-02: a wrong-but-confident media recommendation from a
system not built to make one is a worse outcome than naming the problem and stepping back.

## What this stage does not do

It does not decide the save-play or escalation is ready to send. That's
`client_facing_approval_gate.md`. It does not retry a broken source itself, that's
`failure_containment.md`.
