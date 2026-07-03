---
name: client-facing-approval-gate
description: The single gate every client-facing or specialist-facing output crosses before it reaches its destination. Nothing that leaves the building, a client email, a WhatsApp, a Slack message to the client, a specialist hand-off, sends without Maya approving it first. No confidence score, draft-quality check, or "this one's routine" exemption ever skips it. A rejected draft is never discarded, it's logged with Maya's stated reason, held on the client's record, and fed to learning-loop. This skill approves or holds what it's given, it never drafts, edits, or improves content. Run when a client-facing draft is ready for a decision, or when asked to "approve this draft," "what's in the approval queue," "hold this one," or "why was this rejected."
user_invocable: true
---

# Client-Facing Approval Gate

This is the trust-anchoring control of the whole hub. Every other skill scores, drafts, and coordinates, but the promise that makes CM safe to hand a client book, "you approve, you own it," is only true because this gate exists and nothing routes around it. Take the gate away and CM stops being an account-manager that proposes and becomes an automation that acts on a client's behalf. The line the whole repo holds to, CM proposes and the human owns, lives or dies here. So this skill does one job and does it without exception: it holds everything meant for a client or a specialist until Maya, specifically, says go.

Adapted from growthenginenowoslawski's `coldoutboundskills` repo (github.com/growthenginenowoslawski/coldoutboundskills, 29 skills across 5 tracks), whose `smartlead-campaign-upload-public` skill enforces an always-draft, never-auto-send mechanic: leads and variants upload to the tool in DRAFT only, "you hit Start manually," on the stated principle that a launch should never happen from a script. I verified that repo still fetches and that this is its documented pattern. It's the same real source I already adapted once in my Outbound Signal OS repo (`outreach-draft-and-send`), there for outbound email sends. I'm reusing it here in a different domain, client-management sends rather than cold outbound, because the underlying mechanic, draft the thing then hold it for an explicit human approval action, generalizes cleanly across both: the channel and the content differ, the gate is identical. I did not find and verify a separate client-success-specific approval-workflow skill to cite, so I'm being plain that this is the outbound draft-then-approve pattern carried across, not a new source.

## Operating Rules (read first)

- **The gate is unconditional. There is no exception, at any confidence level, full stop.** No signal score, no draft-quality self-check, no "this one's clearly fine" shortcut skips Maya's approval. An early design draft proposed auto-sending high-confidence save-plays; it was vetoed before it shipped (`context/decisions-log.md`, 2026-03-19). Confidence in a draft's quality is a different question from whether a human should own the decision to send it. Every draft, no matter how good, waits.
- **This skill approves or holds. It never drafts, edits, or improves.** If a draft keeps getting rejected, fixing it is `learning-loop`'s job, feeding back into whichever stage produced it, not this gate's job to rewrite in place.
- **Internal-only artifacts do not cross this gate.** An internal run note, an internal Slack summary for the delivery team, a scored client-book row, none of that is client-facing. The moment content is meant for someone outside the operating team, it does.
- **A rejection is logged, never silently retried.** A rejected draft is held with Maya's stated reason and routed to `learning-loop`. Re-sending the same idea with different wording, without understanding why it was rejected, is exactly what this gate exists to stop.
- **Approval is per-draft and explicit.** Approving one weekly update does not pre-approve next week's. Each specific piece of client-facing content gets its own decision against its own record.

## Intended Integrations (not live in this demo)

- **Gmail / a mail API** would deliver an approved client email once Maya releases it.
- **Slack and a WhatsApp Business API provider** would deliver approved client-facing Slack posts and WhatsApp messages, and could host the approval action itself (an approve/reject tap on each queued draft).
- **An approval-queue UI** would be the surface Maya actually works from: pending drafts, the reason field on a rejection, the audit trail of what was approved and when.
- None of these are wired into this repo. Right now this skill produces a structured queue record, a decision, and a routed outcome, and stops there. Every step past "held for Maya" is stated, not executed.

## Step 1: Decide Whether This Output Crosses the Gate

Take the output handed over by an upstream skill (`handoff-intake` through `approval-pack-assembler`) and ask one question: is this meant for someone outside the operating team? A client email, a weekly client update, a save-play note, a re-engagement message, a client-facing escalation, a hand-off note to a specialist agent, all cross. An internal run note, an internal team summary, a scored client-book row, do not (`directives/client_facing_approval_gate.md`). If it's internal-only, it passes straight through untouched and this skill records nothing further. If it's client-facing or specialist-facing, continue.

## Step 2: Present the Draft for Approval

Log the draft into the queue as `PENDING_APPROVAL` with everything Maya needs to make the call in one look: the client, the destination (which channel, which recipient), the exact draft text as written, the upstream skill that produced it, and any evidence or client-book context the draft leans on. This skill does not touch the text. It presents what it was given, cleanly, so the decision is Maya's and the record shows exactly what she was deciding on.

## Step 3: The Approval Path

When Maya approves a specific draft, mark it `APPROVED` on the queue record with a timestamp, and release it to its destination. For a draft that came from the retention or reporting flow, an approval is what unlocks `approval-pack-assembler`: the raw approved draft becomes the actual client-facing update plus, where relevant, the hand-off note to the specialist agent. The approval is the trigger for the pack, not a formality after it. Write the approved state through `client-book-sync` so the account's record shows what went out and when. Nothing about the content changes on approval; approval only changes its status from held to released.

## Step 4: The Rejection Path

When Maya rejects a draft, it does not vanish and it is not quietly resent in a new shape. Mark it `REJECTED`, capture Maya's stated reason verbatim, and do two things with it: hold the rejection on that account's record through `client-book-sync`, and route it to `learning-loop`. One rejection is a single correction. A pattern of rejections on the same kind of draft (every save-play note reworded and held, every report intro sent back) is a signal that the drafting logic upstream needs adjusting, which is `learning-loop`'s call to make against the stage that produced it, not this gate's. This gate's job ends at logging the reason and routing it.

## Step 5: What This Gate Never Does

It never rewrites a rejected draft to try to get it past itself. It never treats a high score or a clean self-check as grounds to skip Maya. It never batch-approves a category of content so future sends of that type go out unseen. If any of those feel tempting to speed things up, that's precisely the pressure the 2026-03-19 decision was made to resist. The gate is slow on purpose where slow means safe.

## Worked Example (fictional)

Two drafts crossing the gate on the same day, from `context/client-book.md`.

**Meridian Wellness Clinic, intake email (APPROVED).** `handoff-intake` produced a welcome-and-next-steps email for Meridian, who just signed: it names the two workspace items already stood up, flags the one missing access (Google Ads) as a friendly ask, and sets the first check-in. It's client-facing, so it crosses (Step 1). Queued for Maya (Step 2):

```
QUEUE: client_facing_approvals
Client: Meridian Wellness Clinic (Onboarding)
Destination: Email, primary contact
Produced by: handoff-intake
Draft: "Hi Sarah, great to have Meridian on board. Your reporting workspace and
shared drive are already set up, links below. One thing to get us fully live: we
still need Google Ads access, here's the 2-minute steps to grant it. I'll send
your first check-in agenda Friday." [full text on record]
Leans on: handoff packet (contract + scope email), workspace-provision output
Status: PENDING_APPROVAL
```

Maya reads it and approves. Marked `APPROVED` with a timestamp and released to Gmail (stated, not wired). The approved state writes through `client-book-sync` onto Meridian's row (Step 3). The content is untouched; only its status changed.

**Lumeo Skincare, save-play note (REJECTED).** `retention-risk-scan` flipped Lumeo red (three stacked signals, including the champion's last real one-to-one at 47 days) and drafted a save-play note re-engaging the quiet champion. Well-built, on-signal, exactly what the scan is supposed to produce. It's client-facing, so it crosses (Step 1) and gets queued (Step 2). Maya rejects it. Her stated reason, captured verbatim: *"Lumeo's champion is on parental leave, not disengaged. This note would read as tone-deaf and land badly the moment she's back. Hold it, and don't re-fire the champion-quiet play until she's returned."* Marked `REJECTED`. The reason is held on Lumeo's record through `client-book-sync` and routed to `learning-loop` (Step 4). This is the whole case for the no-exception rule in one example: the draft's quality was never the problem. Maya held context the system couldn't see, and no confidence score on that draft should ever have been allowed to skip her. `learning-loop` takes the pattern (champion-quiet firing without a check for known leave/OOO context) back to `retention-risk-scan`. This gate does not rewrite the note.

## Rules

- The gate is unconditional. No score, no self-check, no "routine" exemption skips Maya's approval, ever (2026-03-19 decision).
- This skill approves or holds. It never drafts, edits, or improves the content it's gating.
- Internal-only artifacts skip the gate. The moment content is meant for someone outside the operating team, it crosses.
- Approval is per-draft and explicit, and an approval on a retention or reporting draft is what unlocks `approval-pack-assembler`.
- A rejection is logged with Maya's stated reason, held on the account's record via `client-book-sync`, and routed to `learning-loop`. It is never silently reworded and resent.
- A pattern of rejections is an upstream-drafting signal for `learning-loop` to act on, not a prompt to try sending the same thing differently.
