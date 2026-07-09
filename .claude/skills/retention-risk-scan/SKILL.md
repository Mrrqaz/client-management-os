---
name: retention-risk-scan
description: Score every active client on a three-signal stack, value not proved this cycle, champion gone quiet past 45 days, and performance drift over two-plus cycles, where no single signal fires a save-play alone and at least two must stack before an account flips RED. Separately watch for operational/source anomalies in the client's own systems (an ad account losing access, a tracking pixel breaking). Relationship risk drafts a save-play; an anomaly drafts a "here's what broke, here's what I'd do" escalation. Neither auto-sends, both cross client-facing-approval-gate, and when the drift is outside CM's scope (media/ROAS) I name it and hand off to the Paid Ads specialist rather than proposing a fix. Run on the client book on a cadence, or when asked to "score retention risk," "which clients are slipping," "who's about to churn," "run the risk scan," "why did this account flip red," or "draft the save-play for X."
user_invocable: true
---

# Retention Risk Scan

Stage 4 of the lifecycle: risk is caught early. Agencies watch performance dashboards, and the accounts that churn usually look fine on the dashboard right up until the cancellation call. What actually decays first is the relationship, not the metric. This stage watches that decay. It scores every active client on signals a dashboard doesn't show, stages a save-play or an escalation when enough of them stack, and never sends anything itself. The point is to catch the quiet slip while there's still time to answer it, not to write a good post-mortem after the client is gone.

Adapted from `VoltAgent/awesome-claude-code-subagents` (github.com/VoltAgent/awesome-claude-code-subagents, 22.8k stars / 2.7k forks, confirmed by direct fetch): its `customer-success-manager` subagent (`categories/08-business-product/customer-success-manager.md`) is the real precedent for treating account-health monitoring, churn early-warning, and risk segmentation as an agent's job. That subagent names the concern (health-score calculation, risk indicators, root-cause analysis) but defines no formula, no tiers, and no firing rule, so none of the scoring mechanics below come from it. A secondary reference, `thatrebeccarae/claude-marketing` (github.com/thatrebeccarae/claude-marketing, 68 stars), ships a `retention-churn-prevention` skill whose customer-health scorecard I verified by direct fetch: six signals blended by weight (product usage 25%, feature adoption 20%, support sentiment 15%, billing health 15%, engagement 15%, NPS/CSAT 10%) into one continuous score. That weighted-scorecard shape is the common pattern, and it's the opposite of what I built here. The stacked-signal rule below (no single signal triggers alone, at least two must be active before an account flips red) is my own design. I re-checked `elijeangilles/revops-skills`, which a sibling repo of mine uses for a hygiene-scoring pattern, and confirmed by fetch it carries nothing on customer health or churn, so I'm not citing it here. I'd rather name the mechanic as mine than dress a blended scorecard up as a stacked gate it isn't. Confidence: primary and secondary sources VERIFIED by fetch; stacked-signal mechanic NOT FOUND externally, so it's my own.

## Operating Rules (read first)

- **No single signal ever triggers a save-play.** One quiet month, one soft outcome, one down cycle is noise. At least two of the three relationship signals must be active at once before an account flips RED. A single active signal raises watch-priority and waits (see `directives/retention_risk.md` and `context/decisions-log.md`, 2026-03-11, for why the champion-quiet threshold moved from 30 to 45 days).
- **Performance drift is a confirming signal, never a trigger on its own.** ROAS or delivery trending down is a lagging read: it shows up only after the relationship has already started to erode. It can complete a stack, it can never start one.
- **Relationship risk and operational anomalies are two different things watched at the same stage.** Relationship risk is scored (Steps 1 to 4). An operational/source anomaly (Step 5) is detected separately and drafts a different artifact. Don't collapse them into one score.
- **I draft, I never send.** Every save-play and every escalation is held for a human. There is no signal count high enough to skip `client-facing-approval-gate` (see `decisions-log.md`, 2026-03-19). Confidence in a draft is not the same question as who owns the decision to send it.
- **I name drift I'm not scoped to fix, and hand it off.** When the problem is media performance, that's a Paid Ads specialist's territory, not mine. I name the drift and draft the hand-off note. I do not propose a budget split or a media fix (`decisions-log.md`, 2026-04-02). A wrong-but-confident media recommendation from a system not built to make one is a worse failure than naming the problem and stepping back.
- **State goes through one writer.** Any tier or watch-priority change I produce is written to the client row through `client-book-sync`, not edited directly, so where every account stands stays auditable.

## Intended Integrations (not live in this demo)

- **GoHighLevel** (the agency's CRM / pipeline / system of record, or an equivalent CRM/CS platform such as HubSpot, Salesforce, or Vitally) would feed usage, contact, and health history so the value-not-proved read is grounded in the record, not a manual recollection.
- **An email/calendar API** (Gmail + Google Calendar, or Outlook) would compute the champion's genuine last one-to-one contact date, so "quiet past 45 days" is measured against real thread and meeting recency instead of estimated.
- **An ad-platform API** (Meta, Google Ads) would feed the ROAS/delivery trend the performance-drift signal reads, and surface operational anomalies (account access dropped, pixel firing broken) as they happen.
- **Stripe billing-health events**, surfaced by `billing-signal-watch` (`directives/billing_signal_watch.md`), feed a separate commercial-distress track into this stage: a failed or declined subscription payment, a downgrade, or involuntary churn is a hard commercial signal, watched alongside the operational/source anomalies in Step 5, not folded into the relationship stack. It drafts a "here's the billing signal, here's what I'd do" escalation that crosses `client-facing-approval-gate` like any other client-facing draft.
- None of these are wired here. This skill demonstrates the scoring and drafting logic against the fixture client book in `context/client-book.md`; the deterministic tier math lives in `executions/retention_risk_score.py`.

## Step 1: Score "Value Not Proved" (lead signal)

Ask the one question a dashboard can't: can anyone, on either side, state this client's business outcome from this cycle's work in a single sentence? Not "we shipped the campaign," an actual outcome. If no one can, the signal is active. This is the lead signal and the one most often missed, because the work can be entirely on time and on spec while nobody can say what it bought the client.

## Step 2: Score "Champion Gone Quiet" (lead signal)

Measure days since the last genuine one-to-one contact with the account's champion, a real human exchange, not an automated report landing in their inbox. Past the 45-day threshold, the signal is active. 45, not 30: the earlier cut fired on almost every account inside two weeks, most of them simply between review cycles and perfectly fine (`decisions-log.md`, 2026-03-11).

## Step 3: Score "Performance Drift" (confirming signal only)

Read the delivery/ROAS trend across cycles. The signal is active only at two or more consecutive down cycles. A single down cycle is noise. And even when active, this signal cannot flip an account red by itself: it only ever confirms a stack the two lead signals already started.

## Step 4: Apply the Stacking Rule

Count the active signals from Steps 1 to 3 and tier the account. This is the exact rule in `executions/retention_risk_score.py`:

| Tier | Active signals | Action |
|---|---|---|
| GREEN | 0 | No action. |
| YELLOW | 1 | Raise watch-priority. No save-play yet. Note which signal is live and re-check next cycle to see if it stacks. |
| RED | 2 or more, stacked | Draft the save-play (Step 6) and escalate to `client-facing-approval-gate`. |

A YELLOW is a deliberate hold, not a soft alarm nobody acts on: it says one thing is live and the system is watching whether a second joins it. Only a stack of two or more crosses into a client-facing draft.

## Step 5: Detect Operational and Source Anomalies (separate track)

Independently of the relationship score, watch the client's own systems for hard operational breaks: an ad account losing access, a tracking pixel that stopped firing, a data source that went dark. These aren't relationship signals and don't enter the Step 4 stack. When one is found, this stage drafts a "here's what broke, here's what I'd do" escalation instead of a save-play. Note the boundary: detecting and escalating the anomaly is this stage's job; retrying a broken source, or containing the system's own failure so it never sends unverified output, is `failure-containment`'s (`directives/failure_containment.md`).

A commercial-distress signal is watched on this same separate track, but it's `billing-signal-watch` that detects it (`directives/billing_signal_watch.md`), not this stage: a Stripe failed/declined payment, a downgrade, or an involuntary-churn event. When `billing-signal-watch` hands one over, this stage treats it exactly like an operational anomaly, as its own escalation, not a fourth entry in the relationship stack, and drafts the "here's the billing signal, here's what I'd do" note for the gate. A billing signal never silently flips the relationship tier; it rides its own track and its own draft.

## Step 6: Draft the Save-Play or the Escalation

- **Relationship RED (Step 4):** draft a save-play, the specific, human next move to re-prove value and re-engage the champion, grounded in which signals stacked and what the record actually shows. Hold it for approval.
- **Operational anomaly (Step 5):** draft the escalation, what broke, the client impact, and the recommended response, within CM's scope.

Both are drafts only. Both route to `client-facing-approval-gate`; once approved, `approval-pack-assembler` turns the draft into the actual client-facing update and any hand-off note.

## Step 7: Hand Off Out-of-Scope Drift, Don't Fix It

When a RED account's drift sits in a specialist's domain, most often media performance behind the performance-drift signal, I stop at naming the drift and drafting the hand-off note to the Paid Ads specialist agent. I do not propose the media fix (`decisions-log.md`, 2026-04-02). CM is the account-manager hub: it owns the relationship and the coordination, and it hands specialist craft to the agent scoped for it. Naming clearly what I'm not qualified to fix is as much the job as flagging what I am.

## Worked Example (fictional)

Two accounts from `context/client-book.md`, matching `executions/retention_risk_score.py`'s `__main__` output exactly.

**Lumeo Skincare** (e-commerce skincare, Maya's account, health RED).

- Step 1, value not proved: **active.** Nobody on either side can state Lumeo's outcome from this month's work in one sentence.
- Step 2, champion quiet: **active.** The champion's last genuine one-to-one was 47 days ago, past the 45-day threshold.
- Step 3, performance drift: **active.** ROAS is down for a second consecutive cycle, so the confirming signal is live.
- Step 4: three signals stacked (`['value_not_proved', 'champion_quiet', 'performance_drift']`), well past the two-signal floor. **RED.** Draft the save-play, escalate to `client-facing-approval-gate`.
- Step 7: the ROAS drift is a media problem. I name it and draft the hand-off note to the Paid Ads specialist. I do not propose a budget split, even though the ROAS numbers are sitting right there in the same stack. `approval-pack-assembler` is what turns Maya's approved draft into the client-facing update and the specialist hand-off.

**Harmony Dental** (dental practice, Maya's account, health GREEN).

- Steps 1 to 3: value is proved (a seasonal campaign beat its target this cycle), the champion's last contact was 12 days ago, and there's no performance drift. Zero signals active.
- Step 4: **GREEN, no action.** This is the clean contrast to Lumeo. A steady account that reads healthy on the relationship signals gets left alone; the stage doesn't manufacture a risk to look busy.

## Rules

- No single relationship signal triggers a save-play. At least two of the three must stack before an account flips RED. One active signal is a YELLOW watch, not a draft.
- Performance drift is a confirming signal only. It needs two-plus down cycles to be active, and it can never start a stack by itself.
- The champion-quiet threshold is 45 days, not 30. A single quiet month is noise (`decisions-log.md`, 2026-03-11).
- Relationship risk and operational anomalies are watched at the same stage but scored separately: one drafts a save-play, the other drafts an escalation.
- I draft, a human sends. No confidence level skips `client-facing-approval-gate` (`decisions-log.md`, 2026-03-19).
- I name out-of-scope drift and hand it off. CM does not propose media fixes (`decisions-log.md`, 2026-04-02).
- Tier and watch-priority changes are written through `client-book-sync`, never edited directly.
