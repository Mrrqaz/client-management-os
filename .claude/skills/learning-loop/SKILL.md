---
name: learning-loop
description: Reads outcomes the rest of the system already produced (which drafts Maya approved as-is vs. edited vs. rejected and why, whether accounts actually recovered after a save-play, whether a proposed escalation fix actually resolved the issue) and compresses them into a reusable pattern log, not a raw event dump. A pattern can change how a drafting stage works by default only after a human reviews and promotes it, never on its own accumulated evidence. Run when asked "what has this system learned," "did the save-play work," "which drafts is Maya approving," "review the outcomes," "check the pattern log," or "can we promote that pattern."
user_invocable: true
---

# Learning Loop

Without this stage, the same drafting mistake repeats quietly, client after client, because nobody is actually checking whether last month's save-play worked. Every approval, edit, rejection, and downstream outcome the system produces is evidence about what's working, and left unexamined it just scrolls off the top of the inbox. This skill turns that evidence into a pattern log the drafting stages can read before they draft the next one. It does not draft anything itself and it never touches a live client account. It only reads outcomes that already happened.

**Adapted from:** coreyhaines31/marketingskills, its `ab-testing` skill (github.com/coreyhaines31/marketingskills). I verified this session that the repo and that skill exist; its statistical-rigor discipline (don't call a result off a thin sample, don't retrofit "this looks like enough" once a number already looks good) and its `Result:` / `Pattern:` experiment-log format are that skill's design, reused here. The adaptation is honest but not one-to-one: an A/B skill compares two variants across a large cohort, and a client book this size never gives me that. So I keep the rigor and drop the false precision. Every pattern here is a candidate hypothesis weighted by how many independent accounts it has been seen across, not a proven result. The distill-into-a-reusable-pattern-instead-of-a-raw-log instinct is the same one the sibling Outbound repo's `campaign-learning-loop` traces to claude-reflect-system and claude-self-improving-skills ("correct once, never re-derive"); I am reusing that framing from the sibling, not re-verifying those two repos here. This skill implements `directives/learning_loop.md`: its three tracked outcome types, its pattern-log-not-event-dump rule, and its human-promotion gate.

## Operating Rules (read first)

- **A pattern changes a drafting default only after a human promotes it. Every time.** Accumulated evidence makes a pattern a *candidate*, never the new default. This loop never silently rewrites `reporting.md` or `retention_risk.md`'s drafting behavior on its own. It proposes and waits, the same way `client-facing-approval-gate` holds a send no matter how confident the draft is (see `context/decisions-log.md`, 2026-03-19).
- **Never call a tactic proven off a single recovery.** One account that came back after a save-play is one data point, not a signal that the save-play works. With a book this small, this is the account-management version of the thin-cohort trap, and it is easy to fool yourself here.
- **Weight every candidate by independent-account count.** A pattern seen across four different clients is worth more than the same pattern seen four times on one client. Record the account spread, not just the raw count, so the human reviewer can see whether one talkative account is carrying the whole "pattern."
- **Save-play outcomes are the only honest test of the risk signals.** Whether an account actually recovered, stayed flat, or still churned is the one measure of whether `retention_risk.md`'s signal stack is predictive rather than just plausible-sounding. A save-play that "read well" and still lost the account is a failed prediction, and it gets logged as one.
- **Compress, don't dump.** A raw list of every send and its outcome is not something the drafting stages can act on. A named pattern with its evidence is. If I can't state the pattern in one sentence, I don't have one yet.
- **This skill drafts nothing and sends nothing.** It reads outcomes only. Generation lives in `reporting-drafter` and `retention-risk-scan`; sending lives behind `client-facing-approval-gate`.

## Intended Integrations (not live in this demo)

- **GoHighLevel** (the agency's CRM / pipeline / system of record, or an equivalent client-analytics backend such as HubSpot or a Postgres client table) would be the live source of post-save-play account outcomes over time (renewal, churn, health-score movement 30/60/90 days after a save-play), instead of the outcomes being read out of `context/client-book.md` and `context/decisions-log.md` by hand here.
- **A scheduled job** would diff this cycle's pattern log against last cycle's and surface which candidate patterns gained or lost evidence, instead of me re-reading the whole log each run.
- **A shared pattern log** (a Notion database or Airtable base) would hold each pattern as a queryable row with its evidence and promotion status, instead of the flat `context/learnings-log.md` file this skill appends to.
- None of these are wired into this repo. This demo runs on whatever outcomes are recorded in the fictional client book and decisions log, and it states plainly when a step depends on an integration it does not have.

## Step 1: Track Approval and Rejection Patterns

For each draft the system produced this cycle (a report, a save-play, an escalation note), read what Maya did with it: approved as-is, edited before approving, or rejected outright, and her stated reason. The reason is the signal. "Approved" tells me nothing reusable; "edited to move the outcome-recap above the re-engagement ask" tells me something a future draft can use.

Group edits by *what kind* of change they were, not by which client. A reorder is a different pattern from a tone softening is a different pattern from a factual correction. Only recurring change-types across independent accounts are candidate patterns; a one-off edit is just an edit.

## Step 2: Track Save-Play Outcomes

For each save-play sent in prior cycles, read what the account did afterward: recovered (health back to green, renewed, champion re-engaged), stayed flat, or still churned. This is the honest test of `retention_risk.md`'s signal stack from Step 1 of that directive (value-not-proved, champion-quiet-past-45-days, performance-drift).

A recovery is not automatically a win for the save-play, and a churn is not automatically its failure. An account can recover for reasons the save-play had nothing to do with, and one can churn despite a perfect one. Record the outcome and note confounders rather than assigning credit off a single case. What earns a candidate pattern is a consistent direction across several independent accounts, not one clean story.

## Step 3: Track Escalation Outcomes

For each operational escalation the system drafted (the "here's what broke, here's what I'd do" note that `retention-risk-scan` produces for a source or data anomaly, per `directives/failure_containment.md`), read whether the proposed fix actually resolved the issue once a human ran it. A proposed fix that got approved and then didn't work is exactly the kind of thing that should lower confidence in that fix-shape next time, and it only gets caught if the outcome is tracked back to the proposal.

Keep the hub boundary from `context/decisions-log.md`, 2026-04-02 in view: where the fix was a specialist's to make (media, not relationship), the honest thing to track is whether *the hand-off* worked, not whether CM's own guess about the media fix would have, because CM isn't scoped to make that guess in the first place.

## Step 4: Compress Into a Pattern Log, Not a Raw Dump

Take the recurring change-types from Step 1, the save-play direction from Step 2, and the escalation results from Step 3, and write each as a one-sentence candidate pattern with its evidence attached: how many independent accounts it's been seen across, and its current promotion status. The evidence line is what keeps a "pattern" honest, it makes a thin one visibly thin.

```
Pattern: [the reusable insight in one sentence]
Kind: [approval/rejection | save-play outcome | escalation outcome]
Evidence: seen across [N] independent accounts ([client names]); [raw count] observations
Confounders: [anything that could explain the outcome other than the pattern]
Status: candidate  (promoted patterns record the promoting reviewer + date)
```

A pattern with one account behind it stays a candidate no matter how clean it looks. The log records that it's thin rather than hiding it.

## Step 5: The Human-Promotion Gate

Present the candidate patterns to the reviewer (Maya) with their evidence lines, and one explicit question per pattern: *does this look real enough to change how a stage drafts by default.* The reviewer's job is not to re-derive anything, it's to sanity-check what the evidence line can't see: whether one account is carrying the pattern, whether a save-play's recovery had an obvious outside cause, whether an "edit pattern" is really just Maya's preference on two drafts that happened to rhyme.

Promotion is a single explicit action after that review, and only then does the pattern get handed to the relevant drafting stage as its new default (a note to `reporting.md` or `retention_risk.md`, applied by a human, not written by this loop). If the reviewer declines to promote a candidate, log why, that reasoning is itself worth keeping so the same thin pattern doesn't get re-proposed next cycle as if it were new.

## Worked Example (fictional)

Reviewing three cycles of Northbeam Studio outcomes from `context/client-book.md`.

**Step 1, approval/rejection:** across the save-plays and reports Maya handled, a change-type recurs. On Lumeo Skincare's red-account save-play, she edited the draft to move the outcome-recap ("here's what this month's work actually produced") above the re-engagement note, rather than opening with the ask to reconnect. The same reorder shows up on a Harmony Dental report and, more weakly, on an Apex Roofing update: outcome first, ask second. Drafts already written outcome-first went through without that edit.

**Step 2, save-play outcome:** Lumeo's save-play was approved and sent; the account moved from red toward yellow over the following cycle (champion replied, a value-recap call got booked). One recovery. I record it, and I record the confounder: a delayed ROAS uptick landed the same week, so I can't hand the save-play sole credit.

**Step 3, escalation outcome:** Apex Roofing's Meta ad-account access drop (detected and drafted by `retention-risk-scan`, the operational-anomaly side of its stage) produced an escalation whose proposed fix (re-invite at the account level, not the asset level) was approved and did resolve it. One clean escalation result.

**Step 4, logged as a candidate, not promoted:**

```
Pattern: save-plays and reports that lead with the outcome-recap before the re-engagement/ask
         get approved without edits more often than the reverse order.
Kind: approval/rejection
Evidence: seen across 3 independent accounts (Lumeo Skincare, Harmony Dental, Apex Roofing);
          Lumeo is the strongest single case (explicit reorder edit on the save-play)
Confounders: small book; Apex instance is weak; could be Maya's personal preference, not a
             client-response pattern, until seen on more accounts
Status: candidate, awaiting Maya's review
```

**Step 5, gate:** this goes to Maya as a candidate with one question: real enough to make outcome-first the default draft order in `reporting.md` and the save-play template in `retention_risk.md`? Three accounts is suggestive, not settled, and I say so. Until she promotes it, `reporting-drafter` and `retention-risk-scan` keep drafting exactly as they do now. The loop proposed; it changed nothing on its own.

## Rules

- A candidate pattern changes a drafting default only after a human promotes it. This loop never rewrites another skill's behavior on accumulated evidence alone.
- Never call a tactic proven off a single recovery or a single edit. Weight every candidate by how many independent accounts it's been seen across, and log confounders.
- Save-play outcomes (recovered / flat / churned) are the honest test of the retention signal stack. A save-play that read well and still lost the account is logged as a failed prediction.
- Compress outcomes into named one-sentence patterns with attached evidence, never a raw event dump. If it can't be stated in one sentence, it isn't a pattern yet.
- This skill reads outcomes only. It drafts nothing, sends nothing, and never touches a live client account.
- When a reviewer declines to promote a candidate, log the reasoning so the same thin pattern isn't re-proposed as new next cycle.
