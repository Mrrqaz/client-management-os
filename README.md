# Client Management OS

**Reference/example implementation assembled to complement the Client Management system demo on my portfolio. This is not the live production Autoage source.** No real credentials, client data, pricing, or proprietary SOP internals are in this repo. Every fictional agency, client, and number below matches the fixture data used in the real Client Management demo, for continuity between the two.

This repo answers a different question than the demo video does. The video shows the hub working an agency's client book end to end. This repo shows how I'd actually architect it: which real, proven patterns I'd start from, how I'd assemble them into something coherent, and how I'd organize the result the way a production system actually gets organized, not as a pile of prompts.

**A note on runtime.** This repo is the **System-Pack / Claude-Code view** of the hub: the skills, directives, and executions as they'd be installed into an AI-native buyer's own agentic OS. The **AI-Employee delivery of the same hub runs on Hermes** (the autonomous employee runtime), 24/7, with **Claude Code as the take-control surface** when the operator wants to step in. Same skills, same gates, same client book; the difference is which surface is the primary orchestration layer. Everything below reads the same on either runtime.

## System map

Five pipeline stages, matched to the real Client Management system's diagram, plus six things that run underneath the whole flow rather than living in one stage (the original four controls, plus two additions beyond that band, `failure-containment` and the `billing-signal-watch` sensor):

```mermaid
flowchart LR
    HAND[handoff-intake] --> WORK[workspace-provision]
    WORK --> REP[reporting-drafter]
    REP --> RISK[retention-risk-scan]
    RISK --> PACK[approval-pack-assembler]
    PACK --> SENT{{"Client update sent"}}

    GATE[client-facing-approval-gate]
    SYNC[client-book-sync]
    LEARN[learning-loop]
    COST[cost-and-risk-guard]
    FAIL[failure-containment]
    BILL[billing-signal-watch]

    HAND -.writes through.-> SYNC
    WORK -.writes through.-> SYNC
    RISK -.writes through.-> SYNC
    PACK -.writes through.-> SYNC
    BILL -.writes through.-> SYNC

    BILL -.commercial signal.-> RISK
    BILL -.MRR / dollar dimension.-> COST

    WORK -.drafts held by.-> GATE
    REP -.drafts held by.-> GATE
    RISK -.drafts held by.-> GATE
    GATE -.releases to.-> PACK
    GATE --> SENT

    RISK -.health tier feeds.-> COST
    COST -.gates re-scans for.-> RISK

    PACK -.outcomes feed.-> LEARN
    LEARN -.informs next draft.-> RISK

    REP -.ungroundable claim.-> FAIL
    RISK -.own failure.-> FAIL
    FAIL -.eligibility gate before.-> GATE

    style SENT fill:#f4f4f4,stroke:#333,stroke-width:2px
```

The flow along the top is the arc a client's account actually moves through. The things underneath aren't a stage anyone visits, they're infrastructure the top row depends on: `client-book-sync` is what every stage writes state through, `client-facing-approval-gate` is what every client-facing draft waits on, `cost-and-risk-guard` is what gates an expensive re-scan, `learning-loop` is what compares outcomes over time and feeds what it learns back into drafting, `failure-containment` is the one addition beyond the original four-box diagram band, and `billing-signal-watch` is a second addition, a Stripe sensor that watches the money-side distress (a failed renewal, a downgrade, an involuntary churn) a relationship score and a performance dashboard both miss, and feeds it to `retention-risk-scan`'s commercial track and `cost-and-risk-guard`'s dollar dimension. The real Client Management scope this repo is modeled on names "handles its own failure cleanly, never sends bad output" as its own trust-closing pillar, distinct from spotting a risk in the client's world, and that earned its own policy rather than being folded into a stage it doesn't quite belong to. See `context/decisions-log.md`'s 2026-04-21 entry for the specific design mistake that decision corrected.

## The skills

| Skill | Diagram stage/control | What it does |
|---|---|---|
| `handoff-intake` | 1. Handoff comes in | Parses a messy post-sale handoff packet (contract, scope email, unclear access) into one structured record: scope, key dates, deliverables, and access gaps, flagging ambiguity instead of guessing |
| `workspace-provision` | 2. Workspace gets built | Builds the client-book row, an onboarding checklist derived from the real deliverables sold, a task board, missing-access flags as tasks (never a blocker), and a drafted intake email |
| `reporting-drafter` | 3. Reporting keeps moving | Drafts the internal Slack summary and the client-facing weekly update, every claim tied to a traced source, wins and blockers named plainly, never smoothed into "on track" |
| `retention-risk-scan` | 4. Risk is caught early | Scores every client on a 3-signal stack (value not proved, champion gone quiet past 45 days, performance drift), no single signal fires alone, and separately detects operational anomalies in the client's own systems |
| `approval-pack-assembler` | 5. Approvals become pack | Compiles one approved draft into everything it sets in motion: the client send, a specialist hand-off note, the client-book update, and the recurring per-account CM pack |
| `client-facing-approval-gate` | Control: Approval before clients | The single, unconditional gate every client-facing or specialist-facing draft crosses before it reaches its destination |
| `client-book-sync` | Control: Client book stays current | Dedupes on a stable account ID, routes every field update through one reason-coded writer, keeps every row complete (stage, health, owner, next action, reasons) |
| `learning-loop` | Control: Learning loop | Tracks approval/rejection patterns and save-play outcomes, compresses them into a candidate pattern log, and requires a human to promote a pattern before it changes a drafting default |
| `cost-and-risk-guard` | Control: Cost + risk control | Gates an expensive re-scan or paid step behind the client's health tier and a cache-freshness check, so spend tracks risk instead of running uniformly across the whole book |
| `failure-containment` | Addition: never sends bad output | Handles this system's own failure to produce a trustworthy draft (a source won't load, two inputs conflict, an approval gets rejected) and enforces the universal never-auto-send-unverified-output gate in front of `client-facing-approval-gate` |
| `billing-signal-watch` | Addition: Stripe money-side sensor | Watches Stripe billing health (failed/declined payments, downgrades, involuntary churn) read-only, hands each event to `retention-risk-scan` as a separate commercial-distress track (never a relationship-stack signal, never an auto-tier-flip), and anchors the account's MRR as the dollar dimension `cost-and-risk-guard` weighs a spend against |

## Why this shape, and where it came from

I mapped the real Client Management system's diagram (five stages, four underlying controls) and its actual scope document before picking a single skill, then researched the best existing public Claude Code skill pattern for each stage and adapted it, the same discipline I used for my other two demo repos, [operator-os](https://github.com/Mrrqaz/operator-os) and [gtm-engineer-os](https://github.com/Mrrqaz/gtm-engineer-os), and for the sibling system repo, [outbound-signal-os](https://github.com/Mrrqaz/outbound-signal-os). Two skills (`failure-containment` and the `billing-signal-watch` Stripe sensor) go beyond the original four-box control band; the README section above explains why. Star and fork counts below are a snapshot from when I checked them, July 2026, and will have moved by the time anyone reads this. The sources, by skill:

- **`handoff-intake`**: two real, verified patterns composed into one this repo needed. **evolsb's `claude-legal-skill`** (356 stars): its extract-key-terms-into-a-table and identify-missing-provisions mechanics, for pulling scope and deliverables out of a vague contract. **rampstackco's `claude-skills`**, the `team-onboarding-playbook`: its "missing access is the most common day-1 failure point" instinct, reframed from employee onboarding to client onboarding. Composing the two into one messy-handoff-to-structured-record parser is my own design, no external skill did that exact thing.
- **`workspace-provision`**: **OneWave AI's `claude-skills`**, the `onboarding-checklist` skill (208 stars / 35 forks): its phased-checklist-from-real-scope engine, with a stricter write-and-send discipline built around it (OneWave's version writes and sends ungated, mine routes through `client-book-sync` and holds for `client-facing-approval-gate`). A lower-confidence secondary, `automazeio/ccpm` (8.2k stars), noted but not sourced from, it's built for software project management, not client onboarding.
- **`reporting-drafter`**: **sgharlow's `claude-code-recipes`**, `Recipe-002-Weekly-Status-Report-Generation` (261 stars): its multi-source-synthesis structure and its internal-vs-client-facing split. That recipe carries no anti-fabrication safeguard, so the source-grounding rule that closes that gap is my own addition. A low-confidence secondary, `amplemarket/skills`'s `pipeline-account-review` (4 stars), noted, nothing sourced from it.
- **`retention-risk-scan`**: **VoltAgent's `awesome-claude-code-subagents`**, the `customer-success-manager` subagent (22.8k stars / 2.7k forks): the real precedent for treating churn early-warning as an agent's job, though it defines no formula. A secondary, **thatrebeccarae's `claude-marketing`**, `retention-churn-prevention` (68 stars): a weighted customer-health scorecard, the opposite shape of what I built (I rejected the blended-score approach on purpose). The stacked-signal rule (no single signal fires alone) is my own design.
- **`approval-pack-assembler`**: **timscheuerai's `content-vault`**, its `repurpose` and `youtube-publisher` skills (19 stars / 7 forks): the closest real precedent for "one thing fans out to several destinations after review," though it fans one piece into content variants, not heterogeneous destinations. The recurring per-account pack compiler and the one-approval-authorizes-one-draft scoping rule are my own design.
- **`client-facing-approval-gate`**: **growthenginenowoslawski's `coldoutboundskills`**, its always-draft-never-auto-launch mechanic, the same real source my Outbound Signal OS repo cites for a different skill (`outreach-draft-and-send`), reused here in a different domain because the underlying mechanic generalizes cleanly.
- **`client-book-sync`**: **TomGranot's `hubspot-admin-skills`** (49 stars, 32 skills), its dedup-on-a-stable-identifier and audit-before-action patterns, the same source my sibling repo cites for the equivalent lead-record mechanic. The single-writer, reason-coded update function itself is my own design.
- **`learning-loop`**: **coreyhaines31's `marketingskills`**, its `ab-testing` skill, the same source my sibling repo cites for its own learning loop: the statistical-rigor discipline and the Result/Pattern log format, reused here for client outcomes instead of campaign variants.
- **`cost-and-risk-guard`**: **wreynoir's `company-enrichment-skill`** (the cheap-check-before-paid-spend gate) and **jeremylongshore's `claude-code-plugins-plus-skills`** (~2.5k stars, its `api-cache-manager` caching pattern), both the same sources my sibling repo cites for its own spend gate, adapted here to a client-health-tier check instead of an ICP-tier check.
- **`failure-containment`**: **wshobson's `agents`** (37.5k stars / 4k forks): its `error-handling-patterns` skill for the retry/circuit-breaker logic, and its `incident-runbook-templates` skill for the escalation shape. The never-auto-send-unverified-output gate itself is my own design, no external skill I found guards that specific edge (the guardrail repos I checked all guard the security edge, not this one).
- **`billing-signal-watch`**: no external Claude Code skill turned up that watches Stripe billing health for churn signals and feeds it into an account-management hub, so I won't attach a star count to a repo that does something else. What it draws on is real in its own right: Stripe's own documented billing-health surface (dunning, `invoice.payment_failed` events, Smart Retries, involuntary-vs-voluntary churn), verifiable in Stripe's Billing docs. The design choice, keeping a billing event on its own commercial-distress track that never enters the relationship signal stack, is my own, a deliberate mirror of how `retention-risk-scan` already separates operational/source anomalies from the relationship signals. Stripe's vocabulary, this repo's separate-track discipline.

Four pieces across this repo have no external Claude Code skill source I could verify, and each skill says so directly instead of implying otherwise: the messy-handoff-to-structured-record composition in `handoff-intake`, the recurring-pack compiler and one-approval-scoping rule in `approval-pack-assembler`, the never-auto-send-unverified-output gate in `failure-containment`, and the billing-as-a-separate-commercial-track composition in `billing-signal-watch` (which leans on Stripe's real billing-health vocabulary but on no existing skill). Those are my own design, and each skill explains what it's informed by even where nothing existed to adapt directly.

## The 3-layer pattern

Built the way I actually structure agentic systems, not a generic repo layout, matching the real Autoage directive/orchestration/execution pattern:

- **`directives/`** (Layer 1): 11 policy SOPs, one per skill, defining what counts as a complete handoff record, what evidence a report needs, how the retention signal stack works, and so on. Named to match the real system's own directive naming convention.
- **`.claude/skills/`** (Layer 2): the 11 skills above, each reading its directive and doing the judgment work a script can't.
- **`executions/`** (Layer 3): 3 small illustrative Python scripts (`retention_risk_score.py`, `cost_risk_gate.py`, `client_book_writer.py`) implementing the pieces that shouldn't be re-reasoned by an LLM every run: a stacked-signal scoring formula, a health-tier spend gate, a single-writer record update. Runnable, fictional data only, no live calls.

My other two demo repos are pure markdown, prompts and worked examples only. This one has a thin real code layer underneath, same as its sibling `outbound-signal-os`, because both repos are demonstrating a system, not an operating identity, and a system that never touches deterministic code isn't how I'd actually build one.

## Tool leverage

Every skill states its intended integrations, the real tools it would connect to, without wiring them live:

| Category | Tools named |
|---|---|
| Handoff and contracts | A shared drive or CLM (Google Drive, PandaDoc), an e-signature platform's API (DocuSign, HelloSign), an email-thread parser |
| Workspace and tasks | A project-management API (Asana, ClickUp, Notion), a shared-drive folder template, a calendar API (Google Calendar, Cal.com) |
| Reporting | A project-management/analytics API, a shared reporting doc template, Slack's API |
| Retention signals | GoHighLevel as the CRM / system of record (or an equivalent CRM/CS platform: HubSpot, Salesforce, Vitally), an email/calendar API for contact recency, an ad-platform API (Meta, Google Ads) |
| Billing signals | Stripe (Billing API + webhooks, read-only): failed/declined payments, downgrades, involuntary churn, and MRR |
| Portal & access verification | Playwright (headless log-in checks and UI provisioning where a portal/ad account exposes no API), gated and owner-approved for anything touching a client's own systems |
| Client-facing sends | Gmail, Slack, WhatsApp Business API, an approval-queue UI |
| CRM / system of record | GoHighLevel (or an equivalent structured backend: a NocoDB- or Airtable-style database) |
| Orchestration / triggers | n8n (Stripe/contract webhooks, approval fan-out, cost-gate re-scans, scheduled hygiene sweeps) |
| Cost / caching | A paid enrichment/analytics provider (gated), a keyed cache store (Redis) |
| Resilience | A retry/backoff library (Tenacity), an alert channel (Slack, PagerDuty) |

## Repo structure

- `CLAUDE.md`: the 3-layer architecture note and operating principles
- `directives/`: the 11 policy SOPs
- `.claude/skills/`: the 11 skills
- `executions/`: 3 illustrative deterministic scripts
- `context/agency-profile.md`: the fictional agency (Northbeam Studio) and AM persona (Maya) running this system
- `context/client-book.md`: the fictional client roster (hero accounts: Meridian Wellness Clinic, Harmony Dental, Apex Roofing, Lumeo Skincare), reused from the real demo video's own fixture data
- `context/decisions-log.md`: fictional seeded decisions showing the skills in use, including one modeled directly on a real design correction I made mid-build

## About me

I'm Shamas (Qaz) Hamad. I build the systems Autoage AI installs for clients, including the Client Management hub this repo complements. Full background and other work: [linkedin.com/in/shamas-hamad-2830b0207](https://linkedin.com/in/shamas-hamad-2830b0207).

Happy to walk through any part of this, or the live system it's modeled on, directly.
