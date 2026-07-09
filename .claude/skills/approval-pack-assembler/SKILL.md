---
name: approval-pack-assembler
description: Compile one approved draft into everything it sets in motion. The client-facing message goes out on the channel it was drafted for, a specialist hand-off note reaches the right agent if one was drafted, the client-book row updates through client-book-sync, and the recurring weekly or monthly CM pack (a running per-account record of what moved, what's pending, and what was escalated) picks it up. Log run notes including every rejection with Maya's stated reason, which feeds learning-loop; a rejected draft is logged, never deleted. Approval on one draft authorizes only that draft on that channel, never a broader action it didn't cover. This is a compiler, not an author: it never drafts original content. Run after client-facing-approval-gate approves a draft, or when asked to "assemble the pack," "compile this week's CM pack," "what fired for this account," or "route the approved update."
user_invocable: true
---

# Approval Pack Assembler

Stage 5 of the lifecycle: approvals become pack. Once Maya approves a draft at `client-facing-approval-gate`, whatever it was (an intake email, a weekly update, a save-play, an escalation), a single approval sets several different things in motion at once: a message has to go out, a specialist may need a hand-off, the client book has to reflect the new state, and the running record for that account has to pick it up. Left uncompiled, those land in four different places (Gmail, a specialist's queue, the client book, a report doc), and a week later nobody can answer "what actually moved on Lumeo this month" without reconstructing it by hand from four tools. This stage exists so the owner sees one account's whole movement in one place, not five disconnected artifacts scattered across the stack. It compiles what already happened this cycle. It never writes the content itself.

Adapted from `timscheuerai/content-vault` (github.com/timscheuerai/content-vault, 19 stars / 7 forks, confirmed by direct fetch): its `repurpose` skill implements a hub-and-spoke fan-out ("one master piece into N channel variants"), and `youtube-publisher` is a real approved-content-to-channel distribution step, with the Obsidian vault's workflow states (Idea → Drafting → Review → Published) standing in for a review-before-publish gate. That is the closest external precedent I found for the "one thing fans out to several destinations after a review" mechanic, and it is what I modeled the fan-out on. But I will be straight about where the match ends: content-vault fans one content piece into N content variants, whereas this stage fans one approved item into heterogeneous destinations (a client send, a specialist hand-off, a record write, a recurring per-account pack), and content-vault has no recurring digest or pack compiler at all. I also checked `coreyhaines31/marketingskills` (confirmed real, cited elsewhere in this repo family): it has `marketing-loops` for recurring scheduled workflows, but nothing that compiles discrete approved outputs into a running per-account pack. So the recurring-pack compiler and the "one approval authorizes only that draft" scoping rule are my own design (NOT FOUND as an external skill), and I would rather say that than dress up a repurposing skill as something it isn't.

## Operating Rules (read first)

- **Approval of one draft is not a blanket authorization.** Approval authorizes sending that draft, on the channel it was drafted for, and nothing else. An approved save-play email does not also authorize a media-spend change, even if the save-play names performance drift as the problem. That authorization, if it is ever given, comes from the specialist's own approval gate, never from this stage inheriting it (`directives/approval_pack.md`).
- **This is a compiler, not an author.** It never drafts original content. The message, the hand-off note, and the report copy were all written upstream (`retention-risk-scan`, `reporting-drafter`, `workspace-provision`, `handoff-intake`) and already cleared the gate. This stage routes, records, and compiles what exists.
- **It does not re-judge the approval.** Whether the draft was good enough to send was decided at `client-facing-approval-gate` before this stage ever runs (`directives/client_facing_approval_gate.md`). This stage assumes an approved item and acts on it; it does not second-guess the call.
- **A rejected draft is logged, never deleted.** If Maya rejected a draft at the gate, it does not vanish. It goes into run notes with her stated reason, because a pattern of rejections on the same kind of draft is exactly the signal `learning-loop` needs (`directives/learning_loop.md`).
- **The client book is written through one path, not here.** This stage does not edit the client-book row directly. It calls `client-book-sync`, which owns `apply_client_update()` in `executions/client_book_writer.py`, so every state change carries a reason and a caller.
- **The pack is assembled, not written fresh.** The weekly or monthly CM pack is a running record compiled from what already fired this cycle, per account. It is not a new document authored each time.

## Intended Integrations (not live in this demo)

- **Channel send APIs** (Gmail, Slack, and the WhatsApp Business API) would deliver the approved client-facing message on whichever channel it was drafted for. Here, "sent" is a logged action against the fixture, not a live send.
- **n8n** would be the trigger/orchestration layer that actually fans this stage out: an approval event at `client-facing-approval-gate` fires the n8n flow that fans this compiler's outputs to their destinations (the channel send, the specialist hand-off queue, the `client-book-sync` write, the pack update), and other cross-skill triggers ride the same layer, a contract-signed event firing `handoff-intake`, a `cost-and-risk-guard` gate result firing a `retention-risk-scan` re-scan. n8n orchestrates the wiring between skills; it never authors content or bypasses a gate. Named as an intended integration, not run here.
- **A specialist hand-off queue** would deliver the approved hand-off note to the right agent (a Paid Ads specialist, an outreach agent). This stage drops the note into that queue; it never acts as the specialist, and the note carries no authority to spend or send on its own.
- **A document or report generator** (a Google Docs or Notion API, or a PDF builder) would render the compiled pack into the artifact Maya actually reads. Here the pack is compiled in-repo against the fixture.
- **`client-book-sync`** owns the write to the client-book row via `executions/client_book_writer.py`. This stage hands it the state change and the reason; the write happens there under the single-writer pattern this repo's `CLAUDE.md` describes.
- None of these are wired into this repo. This skill demonstrates the routing, recording, and compilation logic against the fixtures in `context/client-book.md`, not a live pipeline.

## Step 1: Take the Approved Item from the Gate

Take the item exactly as `client-facing-approval-gate` released it: the approved draft, its type (intake email, weekly update, save-play, escalation), the channel it was drafted for, the account it belongs to, and any paired specialist hand-off note that was presented and approved alongside it. Also take any draft Maya rejected this cycle, with her reason. Note what is present; do not add a destination the approved item did not already carry. If a hand-off note was not drafted and approved, Step 3 does not invent one.

## Step 2: Route the Client-Facing Message to Its Channel

Send the approved message on the channel it was drafted for, and only that channel. A save-play written as an email goes out as email, not also as a WhatsApp because that channel was handy. Record the send (channel, account, timestamp, the draft it corresponds to). The scope rule holds here: this send executes the approved draft and nothing broader.

## Step 3: Generate the Specialist Hand-off Note Where One Was Drafted

Only if the approved item came paired with a specialist hand-off note, route that note to the specialist's queue (the Paid Ads agent, the outreach agent, the human team). The note is a brief, not an instruction to act: it does not authorize the specialist to spend, change a campaign, or send anything. The specialist's own approval gate governs that. If no hand-off note was drafted and approved upstream, skip this step; the compiler does not author one.

## Step 4: Update the Client-Book Row Through client-book-sync

Hand `client-book-sync` the state change this approval produced (lifecycle stage, health, owner, next action) with a reason string naming this stage and what fired, and let it write through `apply_client_update()`. This stage never edits the row itself. Example reason: "approval-pack-assembler: save-play sent to champion, Paid Ads hand-off queued, health held red pending reply."

## Step 5: Compile the Recurring Pack

Roll everything that fired this cycle into the account's weekly or monthly CM pack, on the client's cadence. The pack is a running per-account record with three standing sections: **what moved** (approved items that went out), **what's pending** (awaiting a client reply, or a specialist's own approval), and **what was escalated** (a risk flip, a save-play, a failure hand-off). It is assembled from Steps 2 through 4, not written fresh, so the pack always matches what actually happened.

## Step 6: Log Run Notes, Including Rejections and Their Reason

Attach run notes to the pack: what fired, what was approved and sent, what is still pending, and what was rejected and why. A rejected draft is logged with Maya's stated reason, not deleted, and carried to `learning-loop` as input, because repeated rejections on the same kind of draft are the pattern the loop is built to catch. The run notes are the audit trail for the cycle: they answer "what did the system do for this account, and what did the human turn down," without reconstructing it from four tools.

## Worked Example (fictional)

**Lumeo Skincare** (`context/client-book.md`), the account `retention-risk-scan` flipped red: value not proved this month, champion quiet 47 days, ROAS down a second cycle. `retention-risk-scan` drafted a save-play (a client-facing update to the champion) plus a paired hand-off note to the Paid Ads specialist about the ROAS drift. Maya approved both at `client-facing-approval-gate`. This stage runs:

- **Step 2, channel:** the save-play was drafted as an email to the champion, so it goes out as email. Logged: save-play sent, email, `acct-lumeo-004`, this cycle.
- **Step 3, hand-off:** the paired note reaches the Paid Ads specialist's queue, framed as "ROAS down two cycles on Lumeo, please review." It does not authorize a spend change. The specialist's own gate decides that. This is the scope rule in action: Maya approved a save-play email, so a save-play email is what went out; the ad-account fix is a separate decision that has not been made.
- **Step 4, client book:** `client-book-sync` writes through `apply_client_update("Lumeo Skincare", {lifecycle_stage: "at-risk", health: "red", next_action: "await champion reply"}, reason="approval-pack-assembler: save-play sent, Paid Ads hand-off queued, health held red pending reply", caller="approval-pack-assembler")`. The row reflects the new state; the reason string says why.
- **Step 5, monthly pack:** Lumeo's entry this cycle reads: **Moved**: save-play emailed to the champion. **Pending**: champion reply; Paid Ads specialist's own review of the ROAS drift. **Escalated**: retention flipped red (value-not-proved + champion-quiet + performance-drift), save-play issued.
- **Step 6, run notes:** save-play fired and was approved and sent; the ad-spend change was *not* authorized by this approval and sits with the specialist; nothing was rejected this cycle. Had Maya rejected the save-play with "too soft for a 47-day-quiet champion," that would be logged verbatim and handed to `learning-loop`, not discarded.

## Rules

- Approval of one draft authorizes only that draft, on its drafted channel. Never let it fan out into an action the draft did not explicitly cover; a broader action needs the specialist's own gate.
- This stage is a compiler, not an author. It routes, records, and packs content written and approved upstream. It never drafts original content and never re-judges the approval.
- Route the client-facing message on the channel it was drafted for, and only that channel.
- Generate the specialist hand-off note only where one was drafted and approved. The note is a brief, not authority to act.
- Write the client-book row only through `client-book-sync`, never directly, so every state change carries a reason and a caller.
- Compile the recurring pack from what already fired this cycle. Never author it fresh, and keep it per-account.
- Log run notes every cycle. A rejected draft is logged with its stated reason and fed to `learning-loop`, never deleted.
