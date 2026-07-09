# Billing Signal Watch

**Status:** Policy (Layer 1). Read by `.claude/skills/billing-signal-watch/SKILL.md`.
**Owner:** Client Management OS.

## Purpose

An account can look fine on every relationship signal and still be quietly failing at the till:
a renewal card that keeps declining, a plan quietly downgraded, a subscription that lapsed into
involuntary churn while nobody was watching the billing tab. Money-side distress is a real
retention signal, and it lives in Stripe, not in the CRM notes or the performance dashboard. This
directive is what watches it, so a commercial slip surfaces as an escalation the same week it
happens, not on the failed-renewal report a month later.

## What gets watched

Stripe billing-health events, read-only:

- **Failed / declined payments** (a `payment_failed` / dunning event, a card that stopped
  working): the lead commercial signal, and the one that most often precedes an involuntary churn.
- **Downgrades**: a plan moved to a lower tier, a reduced seat count, a dropped add-on. Real
  revenue erosion even when nothing "broke."
- **Involuntary churn**: a subscription that lapsed or cancelled through failed billing rather than
  a stated decision, the churn nobody chose and nobody would have caught by reading sentiment.

## Two things a billing signal does

1. **It feeds `retention_risk.md`'s commercial-distress track.** A billing event is handed to
   `retention-risk-scan` as its own separate track, the same shape as an operational/source
   anomaly, never a fourth entry in the relationship signal stack. It drafts a "here's the billing
   signal, here's what I'd do" escalation, and that draft crosses `client_facing_approval_gate.md`
   like anything else client-facing. A billing signal never silently flips the relationship tier.
2. **It anchors the dollar dimension in `cost_and_risk_guard.md`.** The account's MRR and billing
   health are what let the cost guard weigh an outsized spend against the revenue actually at risk.
   The tier gate still decides *whether* to spend; the Stripe figure sharpens *how much* is worth
   escalating for.

## The write path

Every billing flag this stage records on a client-book row goes through `client_book_sync.md`'s
single writer with `caller="billing-signal-watch"` and a reason string, never a direct field edit.
This stage detects and hands off; it does not own state.

## What this stage does not do

It never touches Stripe's write side: no refund, no plan change, no dunning-email send, no retry
of a customer's card. It reads billing health and drafts an escalation for a human. It does not
score the relationship (that's `retention_risk.md`) and it does not decide the health tier. It
watches the money-side signal and hands it to the stages that act on it.
