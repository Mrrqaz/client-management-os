# Decisions Log (fictional, seeded)

Four fictional decisions showing how the skills below actually get used and corrected in
practice. Dates are illustrative, not real Autoage history.

## 2026-03-11: Champion-quiet threshold set at 45 days, not 30

**What happened:** the first cut of `retention-risk-scan` flagged "champion gone quiet" at 30
days of no genuine one-to-one contact. It fired on almost every account within the first two
weeks, most of them fine, just naturally quiet between review cycles.

**Fix:** raised the threshold to 45 days and required it to stack with at least one other
signal before the account flips red on its own. A single quiet month isn't a save-play, three
things going wrong at once is.

**Rule extracted:** a lagging or noisy signal should never trigger an escalation alone. It
should raise a client's watch-priority and wait to see if it stacks. Encoded in
`directives/retention_risk.md` and `executions/retention_risk_score.py`.

## 2026-03-19: No auto-send at any confidence level, full stop

**What happened:** an early design draft considered letting `approval-pack-assembler`
auto-send a save-play note if the signal score was high enough and the draft passed a
self-check. It got vetoed before it shipped.

**Fix:** every client-facing send, no matter how confident the system is in its own draft,
routes through `client-facing-approval-gate`. There is no confidence threshold that skips
Maya's approval. The gate isn't a fallback for uncertain cases, it's unconditional.

**Rule extracted:** confidence in a draft's quality is not the same question as whether a
human should own the decision to send it. Encoded in `directives/client_facing_approval_gate.md`.

## 2026-04-02: CM hands off the fix, it doesn't perform it

**What happened:** while building the Lumeo Skincare save-play, it would have been easy to
have `retention-risk-scan` propose a specific new ad budget split, since the ROAS numbers were
right there in the same signal stack.

**Fix:** the skill stops at naming the drift and drafting the hand-off note to the Paid Ads
specialist agent. It does not propose a media fix, because CM isn't scoped to do media work
and a wrong-but-confident media recommendation is a worse failure mode than no recommendation.

**Rule extracted:** a hub should name what it isn't qualified to fix as clearly as it names
what it is. Encoded in `directives/retention_risk.md` and the hand-off note format in
`directives/approval_pack.md`.

## 2026-04-14: Missing access flags a task, it never blocks the whole workspace

**What happened:** Meridian Wellness Clinic's handoff packet was missing Google Ads access.
The first version of `workspace-provision` held the entire kickoff workspace until every piece
of access was confirmed, which meant a client with one missing login got no onboarding
materials at all for days.

**Fix:** missing access becomes a flagged task on the new client-book row, not a blocker on the
whole workspace. Everything that doesn't depend on the missing piece still gets built.

**Rule extracted:** one incomplete input shouldn't stall everything that doesn't need it.
Encoded in `directives/workspace_provisioning.md`.

## 2026-04-21: One anomaly, one owner, not two

**What happened:** an early build gave both `retention-risk-scan` and `failure-containment` a
version of "detect a fire in the client's world" (an ad account losing access, a tracking pixel
breaking). Two skills ended up describing the same incident, Apex Roofing's Meta ad-account
access drop, as their own worked example, each claiming to be the one that spotted it and drafted
the escalation.

**Fix:** `retention-risk-scan` owns that detection and drafting end to end, matching the
diagram's own stage-4 text ("watches health, source errors, and quiet champions, then stages a
save-play or escalation"). `failure-containment` was narrowed to this system's own failure to
produce a trustworthy draft, from any stage, plus the universal never-auto-send eligibility
gate every client-facing draft passes through before `client-facing-approval-gate`, whichever
stage produced it.

**Rule extracted:** when two skills can both plausibly own a mechanic, the diagram's own stage
labels are the tiebreaker, not which skill got built first. Encoded in
`directives/retention_risk.md` and `directives/failure_containment.md`.
