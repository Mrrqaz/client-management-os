# Client Book (fictional)

Four fictional Northbeam Studio clients, each illustrating a different stage of the lifecycle
this system manages. Reused from the real CM demo's fixture batch for continuity with the demo
video. The real demo's client book runs to about seven accounts; this repo only gives worked
examples for the four that actually appear in the demo's four acts, rather than inventing rows
for the rest of the book.

| Client | Industry | Lifecycle stage | Health | Owner | Appears in |
|---|---|---|---|---|---|
| Meridian Wellness Clinic | Wellness / health clinic | Onboarding | New (unscored) | Maya | `handoff-intake`, `workspace-provision` |
| Harmony Dental | Dental practice | Active | Green | Maya | `reporting-drafter` |
| Apex Roofing | Roofing / home services | Active | Yellow | Maya | `reporting-drafter`, `retention-risk-scan` |
| Lumeo Skincare | E-commerce skincare | Active | Red | Maya | `retention-risk-scan`, `approval-pack-assembler` |

## Meridian Wellness Clinic

Just signed. The handoff packet is the usual mess: a contract, a scope paragraph in an email
thread, and no clean list of what access Northbeam actually has yet. This is the hero example
for `handoff-intake` and `workspace-provision`, onboarding stood up in minutes instead of the
half-day it used to take.

## Harmony Dental

A steady account. This week's report is a genuine win: a seasonal campaign beat its target.
Used in `reporting-drafter` as the "good news" half of the weekly reporting pair.

## Apex Roofing

A steady account with a rough week. The weekly report has a real blocker to name (a creative
approval sat waiting from the client's side), and separately, mid-cycle, the Meta ad account's
access drops. Apex is the shared example across `reporting-drafter` (the blocker in the report)
and `retention-risk-scan` (the ad-account access anomaly, detected and escalated as an
operational risk, not a relationship one). `failure-containment`'s universal eligibility gate
also touches that escalation on its way to approval, the same as any other client-facing draft
in this repo, but the detection and drafting belong to `retention-risk-scan`.

## Lumeo Skincare

The account that's quietly slipping. Three signals stack: nobody can state Lumeo's outcome
from this month's work in one sentence, the champion's last real one-to-one was 47 days ago,
and ROAS is down for a second cycle running. `retention-risk-scan` flips this account red and
drafts the save-play; `approval-pack-assembler` is what turns that draft, once Maya approves
it, into the actual client-facing update and the hand-off note to the Paid Ads specialist.
