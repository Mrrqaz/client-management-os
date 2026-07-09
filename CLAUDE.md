# Client Management OS

This is a reference implementation of a **Client Management (CM) hub**: one AI account-manager
spanning a client's whole post-close lifecycle (onboarding, maintenance, reporting, retention
monitoring, error handling), built to complement the Client Management system demo on my
portfolio. It exists to show how I'd actually architect this, not to describe it in prose.

## The hub principle

CM is an orchestration/account-manager hub, not a do-everything agent. It monitors, scores,
drafts, and coordinates. It hands specialist craft (media buying, outreach) to the dedicated
agents or the human team. It never performs that craft itself. Every client-facing move is
drafted and held for a human to approve. The line I hold to throughout this repo: CM proposes,
the human owns.

## System shape

Five pipeline stages a client moves through, plus six things that run underneath the whole
flow rather than living in one stage:

1. `handoff-intake` (Stage 1: Handoff comes in)
2. `workspace-provision` (Stage 2: Workspace gets built)
3. `reporting-drafter` (Stage 3: Reporting keeps moving)
4. `retention-risk-scan` (Stage 4: Risk is caught early)
5. `approval-pack-assembler` (Stage 5: Approvals become pack)
6. `client-facing-approval-gate` (Control: Approval before clients)
7. `client-book-sync` (Control: Client book stays current)
8. `learning-loop` (Control: Learning loop)
9. `cost-and-risk-guard` (Control: Cost + risk control)
10. `failure-containment` (Control: never auto-send bad output)
11. `billing-signal-watch` (Sensor: Stripe money-side distress)

Stages 1-5 are the visible arc a client's account moves through. Stages 6-11 aren't a
scene anyone visits, they're infrastructure every stage above depends on. `failure-containment`
is the one addition beyond the original four-box diagram band, because the real CM scope
names "handles its own failure cleanly, never sends bad output" as its own trust-closing pillar
distinct from spotting risk in the client's world, and that deserved its own policy rather than
being folded into a stage it doesn't quite belong to. `billing-signal-watch` is a second
addition: a read-only Stripe sensor that catches money-side distress (a failed renewal, a
downgrade, an involuntary churn) a relationship score and a performance dashboard both miss, and
feeds it to `retention-risk-scan`'s commercial-distress track and `cost-and-risk-guard`'s dollar
dimension. See `context/decisions-log.md` for the reasoning I logged on the failure-containment
call.

## Operating principles

1. **Autonomous inside the job, gated at the edge.** Scoring, drafting, and internal analysis
   run freely. Anything that leaves the building (a client email, a WhatsApp, a Slack post to
   the client, a specialist hand-off) crosses `client-facing-approval-gate` first.
2. **The hub coordinates, specialists execute.** `retention-risk-scan` can flag that a client's
   ad performance is drifting. It hands the fix to a Paid Ads specialist agent. It never touches
   the ad account itself.
3. **Never send unverified output.** `failure-containment` is a hard stop, not a best-effort
   retry. If a source won't load or a draft can't be evidence-grounded, the system logs it and
   escalates. It does not guess and send anyway.
4. **The client book is the single source of truth for state.** Every skill writes lifecycle
   stage, health, owner, and next action through one function in `client-book-sync`. No skill
   maintains its own shadow copy of where an account stands.
5. **Spend-aware.** Paid enrichment, extra research calls, and anything that costs money or
   API budget gates behind a cheap deterministic check first (`cost-and-risk-guard`), the same
   discipline as the spend gate in my Outbound Signal OS repo, reused here because it's the
   right pattern for both.
6. **Integrations are stated, not wired.** Every skill names the real tool/API it would connect
   to (a shared drive or Sheet, Gmail / Slack / the WhatsApp Business API, GoHighLevel as the CRM /
   system of record, Stripe for billing signals, Playwright for portal/access checks, n8n as the
   trigger/orchestration layer, a specialist agent). None of it is live in this repo.

## Runtime: System Pack view, Hermes for the AI-Employee delivery

This repo is the **System-Pack / Claude-Code view** of the CM hub: the skills, directives, and
executions as they'd be installed into an AI-native buyer's own agentic OS. The **AI-Employee
delivery of the same hub runs on Hermes** (the autonomous employee runtime), 24/7, with **Claude
Code as the take-control surface** when the operator wants to step in. Same skills, same gates,
same client book; the route only changes which surface is the primary orchestration layer.
`n8n` is the trigger/orchestration layer underneath either route, firing the cross-skill triggers
(contract-signed → `handoff-intake`, approval → `approval-pack-assembler` fan-out, cost-gate →
`retention-risk-scan` re-scan, Stripe webhook → `billing-signal-watch`).

## File map

- `context/agency-profile.md`: the fictional agency running CM and its AM persona
- `context/client-book.md`: the fictional client roster the worked examples reference
- `context/decisions-log.md`: fictional seeded decisions showing the skills in use, including
  one modeled directly on a real principle from the production CM scope
- `directives/`: 11 policy SOPs, one per skill
- `.claude/skills/`: the 11 skills
- `executions/`: 3 illustrative deterministic scripts

## Worked example

All worked examples reference a fictional UK marketing agency, **Northbeam Studio**, its AM
**Maya**, and four fictional clients at different lifecycle stages (`context/client-book.md`).
This is the same fixture set used in the real CM demo, reused here for continuity between the
video and this repo, not invented fresh for this repo.
