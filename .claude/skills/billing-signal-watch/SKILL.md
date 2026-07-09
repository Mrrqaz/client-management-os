---
name: billing-signal-watch
description: Watch Stripe billing-health for the money-side distress a relationship score and a performance dashboard both miss, a failed or declined subscription payment, a plan downgrade, an involuntary churn, and surface it as its own commercial signal. Hands each event to retention-risk-scan as a separate commercial-distress track (never a fourth entry in the relationship stack, never an auto-tier-flip), which drafts a gated escalation, and anchors the account's MRR as the dollar dimension cost-and-risk-guard weighs an outsized spend against. Reads billing only, never touches Stripe's write side, and writes any flag through client-book-sync's single writer. Run on the client book on a cadence, when a billing webhook fires, or when asked to "check billing health," "which accounts have a failed payment," "did anyone downgrade," "who churned involuntarily," or "what's the MRR at risk on X."
user_invocable: true
---

# Billing Signal Watch

An account can pass every relationship signal and still be quietly failing at the till. The champion is warm, the reports read fine, and meanwhile a renewal card has declined three times and the subscription is one dunning cycle from lapsing. That slip doesn't show up in sentiment or in ROAS. It shows up in Stripe, and if nobody is watching the billing tab it surfaces a month late, on the failed-renewal report, after the account has already churned involuntarily. This skill watches the money-side signal so it lands as an escalation the same week it happens. It reads billing health and drafts; it never touches a customer's card, a plan, or a dunning email.

Adapted from: I did not find a public Claude Code skill that watches Stripe billing health for churn signals and feeds it into an account-management hub, and I'd rather say that plainly than attach a star count to a repo that does something else. What this skill draws on is real and citable in its own right: Stripe's own documented billing-health concepts (dunning, failed-payment/`invoice.payment_failed` events, Smart Retries, and involuntary vs voluntary churn) are the vocabulary and the event surface this stage reads, verifiable in Stripe's Billing docs rather than borrowed from a skill. The structural design, treating a billing event as a *commercial-distress track that rides alongside the relationship score but never enters its stack*, is my own, and it's a deliberate mirror of how `retention-risk-scan` already keeps operational/source anomalies on a separate track from the relationship signals (`directives/retention_risk.md`). So: the billing vocabulary is Stripe's, the separate-track discipline is this repo's own, reused from the anomaly track next door. Confidence: Stripe concepts VERIFIED as real product surface; no external Claude Code skill found for this exact job, so the composition is my own design.

## Operating Rules (read first)

- **Read-only against Stripe, always.** This skill watches billing health. It never issues a refund, changes a plan, sends a dunning email, or retries a customer's card. Anything that would touch Stripe's write side or the client's money is out of scope, full stop, and would be a specialist/human action behind its own gate, never this watcher's.
- **A billing event is a separate track, never a fourth relationship signal.** A failed payment does not join `value_not_proved`, `champion_quiet`, and `performance_drift` in the stack, and it never silently flips an account's relationship tier. It rides its own commercial-distress track, exactly the way an operational/source anomaly does (`directives/retention_risk.md`), and drafts its own escalation.
- **I detect and hand off, I don't score the relationship.** `retention-risk-scan` owns the health tier. This skill hands it a billing event and hands `cost-and-risk-guard` an MRR figure. It does not decide what "at risk" means overall.
- **Every draft is gated.** The escalation a billing signal produces is client-facing, so it crosses `client-facing-approval-gate` like anything else. No billing event, however unambiguous a declined card looks, auto-sends a client a message.
- **State goes through one writer.** Any billing flag recorded on a client row is written through `client-book-sync`'s `apply_client_update()` with `caller="billing-signal-watch"` and a reason, never a direct field edit (`directives/client_book_sync.md`).

## Intended Integrations (not live in this demo)

- **Stripe** (the Billing API + webhooks) is the live source: `invoice.payment_failed` and dunning events for failed/declined payments, subscription-update events for downgrades, and subscription-deleted/lapsed events for involuntary churn, plus the MRR figure per account. This skill would subscribe read-only; it would hold no key that can charge, refund, or change a plan.
- **n8n** would carry the trigger: a Stripe webhook lands on the n8n orchestration layer (the same layer described in `client-book-sync` and `approval-pack-assembler`), which fires this skill to classify the event and hand it onward. On a quiet cadence with no webhook, a scheduled n8n run would sweep billing health directly.
- **`retention-risk-scan`** is the downstream consumer of the commercial-distress track, and **`cost-and-risk-guard`** is the consumer of the MRR/dollar dimension. **`client-book-sync`** owns the write of any flag onto the row.
- None of these are wired into this repo. This skill demonstrates the classification and hand-off logic against the fixture client book in `context/client-book.md`; no live Stripe call is made.

## Step 1: Read the Billing Event

Take the billing event as Stripe would surface it, its type (failed/declined payment, downgrade, involuntary churn), the account it belongs to, the amount and MRR involved, and how many prior retries or failures preceded it. A single first-attempt decline is not the same as a third dunning failure; record the sequence, because a card that failed once and then cleared is noise, and a card on its final retry is nearly a churn.

## Step 2: Classify the Signal

Sort the event into one of the three commercial-distress kinds:

- **Failed / declined payment**: the lead commercial signal. Weight it by where it sits in the dunning sequence, a final-retry failure is a near-churn, a first decline is a watch item.
- **Downgrade**: real revenue erosion even when nothing broke. Record the MRR delta, not just the fact of the downgrade.
- **Involuntary churn**: a lapse or cancellation through failed billing rather than a stated decision. This is the churn nobody chose, and the one this whole stage exists to catch before it's final.

## Step 3: Hand the Event to retention-risk-scan's Commercial Track

Pass the classified event to `retention-risk-scan` as a commercial-distress item on its separate track (`directives/retention_risk.md`), the same way an operational/source anomaly is handed over. It drafts a "here's the billing signal, here's what I'd do" escalation. The event does not enter the relationship signal stack and does not flip the relationship tier on its own. If the account is already RED on relationship signals, the billing event strengthens the escalation's context; it does not double-count as a stacked signal.

## Step 4: Anchor the Dollar Dimension for cost-and-risk-guard

Hand `cost-and-risk-guard` the account's MRR and billing health so its Step 3 escalate-before-spend decision is weighed against the revenue actually at risk (`directives/cost_and_risk_guard.md`). A RED account carrying meaningful MRR justifies a deeper paid look than a RED account on a token plan. This never overrides the tier gate, a GREEN account is still skipped regardless of MRR; the figure only sharpens how an outsized spend on an already-warranted account is judged.

## Step 5: Record the Flag Through the Single Writer

Write the billing flag onto the client's row through `client-book-sync` with a reason and `caller="billing-signal-watch"`, so the account's record shows the commercial signal and when it fired, auditable like every other state change. This skill never edits the row directly.

## Worked Example (fictional)

**Lumeo Skincare** (`context/client-book.md`), the account `retention-risk-scan` already flipped red on three stacked relationship signals. Mid-cycle, Stripe reports a **declined renewal payment** on Lumeo's £4k/month subscription, third retry, dunning nearly exhausted.

- **Step 1-2:** classified as a failed/declined payment on its final retry, one dunning cycle from an involuntary churn. Not a first-attempt blip.
- **Step 3:** handed to `retention-risk-scan`'s commercial track as its own item. It drafts a billing escalation ("Lumeo's renewal has failed three times and is about to lapse involuntarily; here's the re-billing / card-update outreach I'd send"). Lumeo is already RED on the relationship stack; this billing event does not become a fourth stacked signal, it rides its own track and its own draft. Both go to `client-facing-approval-gate`; nothing auto-sends.
- **Step 4:** hands `cost-and-risk-guard` Lumeo's £4k MRR. That's the figure the guard's Step 3 uses when Lumeo's out-of-cadence re-scan escalates for approval: "RED account, £4k MRR at risk, cache aged past the window, approve the re-scan?" The tier already warranted the look; the MRR is why it's clearly worth the spend.
- **Step 5:** the billing flag is written to Lumeo's row through `client-book-sync`, `caller="billing-signal-watch"`, reason "Stripe renewal declined, 3rd retry, involuntary churn imminent."

Contrast, **Harmony Dental** (GREEN): its subscription is current, no failed payment, no downgrade. This skill records nothing, hands nothing to either consumer, and does not manufacture a commercial signal to look busy, the same discipline `retention-risk-scan` holds on a clean relationship read.

## Rules

- Read-only against Stripe. This skill never refunds, re-charges, changes a plan, or sends a dunning email. It watches and drafts.
- A billing event is a separate commercial-distress track, never a fourth relationship signal, and never an auto-tier-flip.
- The escalation a billing signal produces is client-facing and crosses `client-facing-approval-gate`. No declined card, however clear, auto-sends the client anything.
- Hand `retention-risk-scan` the event and `cost-and-risk-guard` the MRR. This skill detects and hands off; it does not score the relationship or set the tier.
- Every billing flag is written through `client-book-sync`'s single writer with a reason and `caller="billing-signal-watch"`, never a direct field edit.
