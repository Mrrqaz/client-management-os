---
name: reporting-drafter
description: Turn the weekly reporting grind for one client into two drafts, an internal Slack summary that posts on its own and a client-facing update that must clear client-facing-approval-gate before it reaches the client. Pulls only the sources already scoped for that client, structures the draft as what happened / what result / what's blocked or at risk / what happens next cycle, and ties every claim to a real pulled source, saying so explicitly when a number can't be traced rather than smoothing over the gap. Names wins and blockers plainly, including whose court a blocker sits in, and never softens a blocker into "on track." Does not decide an account is slipping, that's retention-risk-scan's call. Run on the weekly reporting cycle, or when asked to "draft this week's report," "write the client update," "pull the reporting sources," or "why does this report say the number couldn't be traced."
user_invocable: true
---

# Reporting Drafter

Stage 3 of the lifecycle: reporting keeps moving. Once a week, per client, this turns pulling sources and writing the update from an hour of manual work per account into a drafting job. The failure mode that matters most here isn't a typo, it's a softened blocker. A stalled creative approval reported as "campaign on track" doesn't just misinform the client, it hides exactly the signal `retention-risk-scan` exists to catch. A run of quietly-smoothed reports is how an account slips for weeks before anyone notices, which is the precise problem Northbeam stood CM up to stop. So this stage reports the slow weeks as slow weeks, and grounds every number in something real, on purpose.

Adapted from `sgharlow/claude-code-recipes` (github.com/sgharlow/claude-code-recipes, 261 stars, confirmed by direct fetch), `Recipe-002-Weekly-Status-Report-Generation`: its multi-source synthesis into a fixed weekly structure (highlights, progress, blockers with severity, next priorities) maps onto this skill's what-happened / result / blocked-or-at-risk / next order, and its "different versions for different audiences from the same raw material" pattern is the internal-vs-client-facing split in Step 5. One honest gap: that recipe is a prompt workflow, not a packaged skill, and it explicitly carries no anti-fabrication safeguard, it leaves accuracy to the human reading it afterward ("are dates, percentages, and specifics correct?"). The source-grounding rule in Step 3 is my own addition, built to close exactly that gap: instead of trusting a human to catch an invented number after the draft is written, I gate each claim on a traced source before it enters the draft, and force an explicit disclosure when a claim can't be traced. A secondary real-world precedent, `amplemarket/skills`'s `pipeline-account-review` (github.com/amplemarket/skills, 4 stars, confirmed by direct fetch), reviews accounts against engagement data in a similar structured way, noted at low confidence only, no rule in this skill is sourced from it.

## Operating Rules (read first)

- **Pull only what's scoped for this client.** Read the sources this client's relationship actually has connected (campaign/delivery metrics, task-board completions, anything logged since the last report). This stage does not go hunting for data outside the connected set to fill a thin week. A thin week reported honestly beats a padded one (`directives/reporting.md`).
- **Every claim in the draft has a source behind it.** A number that can't be traced to a pulled input does not go in the draft as fact. The draft says the claim couldn't be traced, plainly, rather than smoothing over the gap. No fabricated metrics, ever, not even a plausible-looking one to round out a section.
- **Name the blocker, don't hedge it.** A real win gets stated as a win. A real blocker gets named as a blocker, including whose court it sits in (client-side, specialist-side, or Northbeam's). Softening a blocker into "on track" is a worse failure than reporting a slow week honestly, because it blinds retention monitoring.
- **Two drafts, one gate.** The internal Slack summary posts on its own and is never client-facing. The client-facing update is a separate draft, different tone, and it crosses `client-facing-approval-gate` before it reaches the client. "It's just a routine update" is not an exemption, and the internal version having already posted is not one either.
- **This stage does not decide an account is slipping.** A run of reports with recurring blockers is a signal for `retention-risk-scan` to pick up, not a health call this stage makes (`directives/retention_risk.md`). CM proposes the report; the account-status judgment lives one stage over.
- **State is written through one function.** Any lifecycle-state change this stage implies (last-reported date, an open blocker worth surfacing) is written through `client-book-sync`, not stamped onto a private copy of the client's row.

## Intended Integrations (not live in this demo)

- **A project-management / analytics API** (a task board, an ad-platform or GA-style reporting endpoint) would feed the scoped metrics and task completions directly, instead of this skill reading whatever the fixture already holds. The scoping rule stays the same: only the sources this client has connected.
- **A shared reporting doc template** (a Google Doc or Sheet the account team already uses) would be where the client-facing draft lands for Maya to edit before approval, rather than being emitted as loose text.
- **Slack's API** would post the internal summary to the account channel automatically. That one send is deliberately not gated, it's internal-only and never leaves the building. The client-facing draft is the one that gates.
- None of this is wired here. This skill demonstrates the pulling, structuring, grounding, and split against the fixture client book in `context/client-book.md`, not a live reporting pipeline.

## Step 1: Pull the Scoped Sources

Read only the sources scoped for this client: campaign and delivery metrics, task-board completions, and anything logged against the account since the last report. Note what each figure's source actually is as you pull it, that provenance is what Step 3 checks against. If a scoped source won't load, record it as unavailable this cycle. Don't substitute an outside source to cover the gap, and don't estimate the missing figure.

## Step 2: Structure the Draft

Every draft states, in this fixed order: **what happened** this cycle, **what result** it produced, **what's blocked or at risk**, and **what happens next cycle**. The order is deliberate, activity before outcome before problem before plan, so a reader can't mistake "we did a lot of things" for "the things worked." A section with nothing real to report says so; it doesn't get padded to look full.

## Step 3: Ground Every Claim in a Pulled Source

Walk each claim in the draft back to a source pulled in Step 1. A claim that traces to a real input stays. A claim that can't be traced does not get stated as fact, the draft names it as untraced instead ("the campaign lift figure couldn't be traced to a pulled source this cycle"). This is the rule the `sgharlow` recipe leaves to after-the-fact human review; here it runs before the draft is done, so an invented number never reaches Maya's desk looking finished. When a claim can't be grounded and it's load-bearing (the whole result of the cycle rests on it), that's a `failure-containment` condition, not something to draft around.

## Step 4: Name Wins and Blockers as What They Are

State a real win plainly. State a real blocker plainly, and say whose court it's in: a client-side approval that's stalled, a specialist-side delay, or a Northbeam miss. Naming the court matters because the next stage and the reader both need to know who has to move for the blocker to clear. Never dress a blocker as "on track." A slow, honest week is a fine thing to report; a smoothed-over one is the failure this whole system is meant to prevent.

## Step 5: Split Internal from Client-Facing

Produce two drafts from the same grounded material. The **internal Slack summary** is candid, short, and posts on its own, it can name the client-side stall bluntly and flag anything for Maya. The **client-facing update** is a separate draft with client-appropriate tone, and it carries the same grounded facts (a blocker stays a blocker in it, just phrased for the client). The client-facing draft goes to Step 6. It does not skip the gate because the internal version already posted, they're two different audiences and only one of them is external.

## Step 6: Route the Drafts

Post the internal summary. Hand the client-facing draft to `client-facing-approval-gate`; it reaches the client only after Maya approves it there. Write any state this cycle implies (last-reported date, an open blocker) through `client-book-sync`. If this client's reports have carried recurring blockers across cycles, flag that pattern for `retention-risk-scan`, but don't make the slipping-account call here.

## Worked Example (fictional)

Two active Northbeam clients from `context/client-book.md`, same cycle.

**Harmony Dental** (dental practice, health Green). The scoped pull shows a seasonal campaign closed the cycle above its target. Every figure traces: the target came from the campaign brief on file, the actual came from the ad-platform metrics scoped to this account. Nothing untraced.

- *Internal Slack draft:* "Harmony Dental, week's a clean win. Seasonal campaign beat target (both figures traced to the campaign brief + platform data). No blockers. Next cycle: hold spend, watch for post-season fall-off."
- *Client-facing draft (→ gate):* what happened (the seasonal campaign ran through the cycle), result (it beat the agreed target, figure grounded in the platform data), blocked/at-risk (nothing this cycle), next (maintain the winning setup and monitor for a seasonal drop). Stated as the genuine win it is, not hedged. Routed to `client-facing-approval-gate` for Maya, even though it's good news and "routine."

**Apex Roofing** (roofing / home services, health Yellow). The scoped pull shows delivery mostly on pace, but a creative approval has been sitting unactioned on the client's side, holding the next flight. The delay is real and traced to the task board; it is not Northbeam's miss.

- *Internal Slack draft:* "Apex Roofing, blocked, not on track. Creative approval has sat on the client's side since [date], next flight can't launch until it clears. Ball is in their court. Flagging: second cycle touching this account's momentum, watch it."
- *Client-facing draft (→ gate):* what happened (delivery continued, creative for the next flight was submitted for approval), result (in-flight work held steady), blocked/at-risk (the next flight is blocked pending the client's sign-off on the submitted creative, named as client-side, not softened into "on track"), next (flight launches within X days of approval landing). Routed to `client-facing-approval-gate`. Because the blocker has now recurred, the pattern is flagged for `retention-risk-scan`, but this stage does not itself declare Apex a slipping account.

Both client-facing drafts cross the gate before the client sees them. Both internal summaries post on their own. Neither draft states a number that wasn't traced back to a pulled source.

## Rules

- Pull only sources scoped to the client. A thin week is reported honestly, never padded with outside data or an estimate.
- No claim enters the draft as fact without a traced source. An untraceable claim is disclosed as untraceable; a load-bearing one that can't be grounded is a `failure-containment` condition.
- Structure is fixed: what happened / result / blocked-or-at-risk / next. Activity is never allowed to read as outcome.
- Name wins as wins and blockers as blockers, including whose court the blocker is in. Softening a blocker into "on track" is the worst failure this stage can commit.
- Internal summary and client-facing update are two drafts. The internal one posts freely; the client-facing one always crosses `client-facing-approval-gate`, routine or not, internal-already-posted or not.
- This stage drafts reports, it does not judge account health. Recurring blockers are a signal handed to `retention-risk-scan`. State changes are written through `client-book-sync`.
