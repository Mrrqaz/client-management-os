---
name: cost-and-risk-guard
description: Cross-cutting cost control that sits underneath every expensive step in the CM pipeline (a fuller re-scan outside the weekly cadence, a specialist's paid tool, a paid enrichment or analytics pull), not a pipeline stage of its own. Before an expensive step runs, a cheap deterministic pre-check decides two things: does this account's current health tier (GREEN/YELLOW/RED) actually warrant the expense, and is there already a fresh cached result covering it. A GREEN account rides the standard weekly cadence; only a YELLOW or RED account justifies the expensive path, and only if its cache has aged past the freshness window. Unusually costly steps escalate for a decision before the spend, not after. Run before any paid re-scan or specialist tool touches an account, or when asked to check the cost gate, check the cache, explain why an account was skipped, or decide whether a re-scan is warranted.
user_invocable: true
---

# Cost And Risk Guard

Scanning an entire client book at full depth every cycle, regardless of whether anything actually moved, burns budget on the accounts that didn't need it, at the expense of the accounts that did. Reporting pulls, retention re-scans, and paid enrichment or analytics calls all cost real money and real API budget across a whole roster, and a healthy account rescanned weekly for no reason is spend taken directly from the account that's quietly slipping and does need a closer look. This is the control that keeps that spend proportional to what each account actually warrants (`directives/cost_and_risk_guard.md`). It's a cross-cutting control sitting underneath the pipeline, not a stage of its own: a `retention-risk-scan` re-scan, or any paid step, checks in here before it spends anything. It's the same discipline as the spend gate in my Outbound Signal OS repo, reused here on purpose because it's the right pattern for both systems, gating on client health tier instead of lead ICP tier.

## Adapted from

Two of the three mechanics below come from real, verified sources. The third is directive-driven design, and I'd rather say that plainly than dress it up as an adaptation.

**The pre-check gate (Step 1): wreynoir/company-enrichment-skill** (github.com/wreynoir/company-enrichment-skill, 0 stars, verified 2026-07-03). Its workflow runs a cheap Tavily search, checks the result against a stored ICP file, and only proceeds to Phase 2's paid Apollo/LeadMagic enrichment if there's a match, "stops and asks before spending credits if they're not a fit." Step 1 below adapts that same match-before-spend structure, swapping the ICP-file check for a client-health-tier check: a GREEN account is the "no match, don't spend" case here, a YELLOW/RED account is the "match, spend is warranted" case. This is the same repo the sibling Outbound repo cites for its analogous gate: the same real mechanic, honestly repurposed for a health-tier gate rather than an ICP-tier one.

**The cache and freshness window (Step 2): jeremylongshore/claude-code-plugins-plus-skills** (github.com/jeremylongshore/claude-code-plugins-plus-skills, badge reads ~2.5k stars on 2026-07-03, consistent with the 2,469 the sibling repo recorded, so treat it as roughly unchanged rather than an exact live figure). Its `api-cache-manager` plugin is a real, generic API-caching pattern (Redis/CDN/HTTP-header caching strategies). It is a general-purpose cache-aside skill, not one built for client-book scanning, so Step 2 adapts a general pattern to this specific use case rather than porting a closer-fitting one, and it's worth saying that directly. Like the sibling, Step 2 deliberately does not adopt stale-while-revalidate; the reasoning is in that step.

**Escalation before spend (Step 3): my own design, directive-driven.** I didn't find this as a citable mechanic in an external Claude Code skill. `directives/cost_and_risk_guard.md` asks for it explicitly ("flags it for a decision before spending, not after"), and Step 3 satisfies that requirement rather than adapting an external source.

## Operating Rules (read first)

- **The gate is a hard pre-check, not a soft signal.** A GREEN account does not get an expensive re-scan "just to be thorough." The whole point of the gate is that it actually gates: standard weekly cadence covers a healthy account, full stop.
- **This skill is a checkpoint, not the doer.** It doesn't run the re-scan or the paid tool itself. It decides whether `retention-risk-scan` or a specialist step is allowed to spend, and logs what happened.
- **It does not decide what "at risk" means.** `retention-risk-scan` (via `directives/retention_risk.md`) owns the health tier. This stage only decides whether, given that tier, the expensive path is worth taking right now.
- **Cache reuse is bounded by the freshness window, never open-ended.** A cache hit inside the window is a legitimate zero-cost result. A cache entry past the window is worth nothing here and goes through the full gated path.
- **Escalate an unusually costly step before the spend, not after.** An account-wide re-scan outside the normal cadence, or a specialist's paid tool, gets flagged for a decision first, so nobody is justifying a spend that already happened.

## Intended Integrations (not live in this demo)

- **A paid enrichment or analytics provider** (an Apollo/Clay-style firmographic API, a paid reporting/analytics data source, or a specialist's paid tool behind `retention-risk-scan`) is the actual thing Step 1's gate protects spend on. In a live build, this skill's gate result is the precondition those tools' calls run behind, not a call this skill makes itself.
- **A keyed cache store** (Redis or similar) would back Step 2 instead of the in-memory dict `executions/cost_risk_gate.py` uses as a stand-in, with a real TTL per scan type instead of the single hardcoded 7-day freshness window shown here.
- **Stripe** (via `billing-signal-watch`) would anchor the dollar dimension the escalate-before-spend decision in Step 3 weighs against: an account's real MRR and its billing health. Health tier decides *whether* an expensive step is warranted; the revenue actually at risk decides *how much* an outsized spend is worth escalating for. A RED account carrying meaningful MRR justifies a deeper paid look than a RED account on a token plan. This never overrides the tier gate (a GREEN account is skipped regardless of MRR); it only sharpens the Step 3 escalation on an account that already cleared Step 1.
- **The client book write path**, via `client-book-sync`'s single-writer pattern, would carry any spend/scan-timestamp fields this control reads and updates, rather than an ad-hoc field edit from inside this skill.

None of these are wired into this repo, and this skill makes no live API calls itself. This is a demonstration of the gating and caching logic. The reference implementation is `executions/cost_risk_gate.py`'s deterministic check; everything past that (the actual provider calls, the actual cache store) is stated, not built.

## Step 1: Run the Pre-Check Gate (health tier warrants the expense)

Read the account's current health tier, set upstream by `retention-risk-scan`. This skill does not recompute health; it reads a tier that was already decided. Compare it against the threshold in `directives/cost_and_risk_guard.md`, matching `executions/cost_risk_gate.py`'s `warrants_expensive_step = health_tier in ("YELLOW", "RED")` check exactly.

- **GREEN (not warranted):** stop here. A healthy account is already covered by the standard weekly cadence; an out-of-cadence expensive step buys nothing. Log the skip with the reason and do not touch Step 2 or any paid step for it. This is the "no match, don't spend" case, flipped from the source pattern: here the account is skipped for being fine, not for being a bad fit.
- **YELLOW or RED (warranted):** proceed to Step 2. A flagged account is the one case where the expensive path can be worth it, but "warranted" is a precondition, not yet a green light to spend. The cache check comes next.

If an account reaches this skill with no health tier on record, that's a process gap: `retention-risk-scan` should have run first. Flag it and hold, rather than inventing a tier to let it through.

## Step 2: Check the Cache Before Allowing a Fresh Spend

For a YELLOW/RED account that cleared Step 1, check whether a cached result already covers it, and how old it is against the freshness window (7 days by default in `executions/cost_risk_gate.py`; the directive requires a defined window but leaves the exact number as policy, matched here to the weekly cadence).

- **Fresh cache hit** (age within the window): skip the expensive step entirely, reuse the cached result, and log the skip as a zero-cost cache hit, not as if nothing ran. A flagged account can still be cheap this cycle if it was already looked at closely a couple of days ago.
- **No cache entry, or cache aged past the window:** the expensive step is allowed to run. This is the only path where money actually gets spent.

One deliberate difference from the general-purpose caching pattern this is adapted from: no stale-while-revalidate. The source pattern would serve a stale entry immediately while refreshing it in the background. This skill does not: an aged scan of a slipping account served as if it were current could hide a change that's exactly why the account is flagged, so an aged cache entry is a hard miss and goes through the full spend-visible path, never a quiet background serve.

## Step 3: Escalate an Unusually Costly Step Before the Spend

Where an allowed step is not just a routine paid pull but unusually costly (an account-wide re-scan outside the normal cadence, a specialist's paid tool with real per-run cost), flag it for a decision before the spend, not after. The Step 1/Step 2 result is the evidence that goes with that flag, and the account's Stripe MRR (via `billing-signal-watch`) is weighed alongside it so the spend is judged against the revenue actually at risk: "RED account, £4k MRR, cache aged past the window, here's the estimated cost, approve the re-scan?" A spend that a human sees before it happens is a controlled cost. A spend explained after the fact is a surprise on the bill. Routine, in-budget paid steps that already cleared Steps 1 and 2 don't need this; it's the outsized ones that escalate first.

## Worked Example (fictional)

Three Northbeam Studio accounts (`context/client-book.md`), run through the gate in order, mirroring `executions/cost_risk_gate.py`'s own `__main__` fixtures. The cache holds one entry, Apex Roofing, scanned 2026-06-30, three days before the fixture's fictional "today" of 2026-07-03.

**Lumeo Skincare, RED, no cache entry.**
Step 1: tier `RED`, warranted (the account that's quietly slipping: three retention signals stacked, per `retention-risk-scan`). Step 2: no cache entry on file, so no fresh result to reuse. The expensive step is allowed: `allowed=True`, reason "Flagged, no fresh cache entry: expensive step allowed to run." Step 3: if the allowed step is an outsized re-scan, it escalates for approval first with the tier and cost attached.

**Apex Roofing, YELLOW, cached 3 days ago.**
Step 1: tier `YELLOW`, warranted. Step 2: cache entry on file, 3 days old against a 7-day window, so it's a fresh hit (3 <= 7). The expensive step is skipped: `cache_hit=True, allowed=False`, reason "Flagged, but cached result is 3d old (freshness window 7d): reuse cache, skip re-spend." Flagged, but already looked at recently enough that re-spending now buys nothing.

**Harmony Dental, GREEN, no cache entry.**
Step 1: tier `GREEN`, not warranted. The gate stops here: `warrants_expensive_step=False, allowed=False`, reason "GREEN: standard weekly cadence covers this account, no expensive step warranted." Step 2 never runs, no cache is even checked, and no paid step is touched. A steady account this week (a seasonal campaign beat its target) rides the normal cadence.

Across this batch: one account cleared to spend (Lumeo, the one genuinely at risk with no recent look), one flagged account cost nothing because its scan was still current (Apex), and one healthy account was never in scope for an out-of-cadence spend at all (Harmony). That's the proportionality `directives/cost_and_risk_guard.md` is asking for.

## Rules

- The Step 1 gate is a hard pre-check: GREEN accounts ride the weekly cadence and don't get an out-of-cadence expensive step. No "just to be thorough" path.
- This skill reads the health tier, it never sets it. `retention-risk-scan` owns what "at risk" means; this stage owns whether the expensive path is worth taking given that tier.
- A cache hit inside the freshness window skips the expensive step entirely. A cache entry aged past the window is a hard miss, not a stale-while-revalidate serve.
- Escalate an unusually costly step for a decision before the spend, with the gate result as evidence. Routine in-budget steps that cleared Steps 1 and 2 don't need it; outsized ones do.
- If an account has no health tier on record, flag the gap back to `retention-risk-scan` rather than guessing a tier to let it through.
- This skill makes no live API calls. The reference implementation is `executions/cost_risk_gate.py`; the provider calls and cache store it would gate are stated, not built.
