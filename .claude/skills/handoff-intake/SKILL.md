---
name: handoff-intake
description: Parse a messy post-sale client handoff packet (a signed contract, scattered scope notes, a sales-to-delivery email thread, and an unclear picture of what access the agency actually has) into one structured record: scope in the client's own words, key dates, the concrete deliverables list, and every access gap the packet implies but hasn't closed. Extracts what it can and flags what's ambiguous instead of guessing, then hands the record to workspace-provision. Run this the moment a client signs and the sale gets thrown over the wall to delivery, or when asked to "process this handoff," "run the intake on the new client," "what did we actually sell them," "what access are we missing," or "why did onboarding stall."
user_invocable: true
---

# Handoff Intake

Stage 1 of the lifecycle: the handoff comes in. A client just signed, and what lands on the delivery side is never clean. It's a contract PDF, a scope paragraph buried in a sales email, a couple of Slack lines, and no straight answer on what accounts the agency can actually log into yet. This stage turns that pile into one structured record every later stage reads from. Done sloppily, two specific things break. A missed access gap doesn't surface until week three, when someone tries to build a campaign and discovers nobody ever got into the ad account, and days evaporate chasing a login that should have been asked for on day one. An unclear scope turns into a scope-drift argument two months in, when the client swears something was included and the agency swears it wasn't, and neither side wrote it down plainly at the start. This stage's whole job is to make both of those failures show up now, cheap, instead of later, expensive.

Adapted from two real, verified public patterns, composed into one this repo needed. `evolsb/claude-legal-skill` (github.com/evolsb/claude-legal-skill, 356 stars, confirmed by direct fetch) is a CUAD-based contract review skill: I borrow its extract-the-key-terms-into-a-table and identify-missing-provisions mechanics, the parts that map to pulling real scope and deliverables out of a vague contract and noticing what a contract quietly leaves out. I don't use its legal risk taxonomy, that's not this job. `rampstackco/claude-skills`' `team-onboarding-playbook` (confirmed by direct fetch) pre-stages "accounts, hardware, and access" before day one and names missing access as "the most common day-1 failure point," which is exactly the access-gap instinct here, reframed from employee onboarding to client onboarding. What neither one does, and what I built, is parse a genuinely messy post-sale handoff packet into scope plus dates plus deliverables plus access gaps as a single record, and hand ambiguity forward as an explicit flagged item rather than resolving it silently. No external skill turned up doing that exact thing, so that composition is my own design, informed by the two patterns above rather than invented from nothing.

## Operating Rules (read first)

- **Extract, don't interpret.** I record what the packet actually says was sold, in the client's or the rep's own words where the contract is vague. I don't upgrade a fuzzy "handle their marketing" into a confident specific scope the paperwork never committed to.
- **A missing access is the single most common failure mode, so I hunt for it deliberately.** Every deliverable implies an account, a login, or a permission. If the packet names the work but never confirms the access to do it, that's a gap, and finding it now is worth more than any other single output of this stage.
- **Ambiguity gets flagged, never guessed.** When the contract and the email thread disagree, or a promised item is too vague to act on, I hand it forward as an explicit flagged item. I do not pick the reading that looks tidiest and bury the disagreement.
- **This stage produces a record, not a workspace.** I don't create the task board, the folders, or the intake email. I produce the structured record `workspace-provision` builds all of that from. Staying in my lane is the point.
- **Nothing here is client-facing.** Intake is internal analysis. It runs freely without an approval gate, because it doesn't send anything. The first thing that does leave the building crosses `client-facing-approval-gate` downstream, not here.

## Intended Integrations (not live in this demo)

- **A shared drive or contract store** (Google Drive, Dropbox, or a CLM like PandaDoc) would be where the signed contract and scope docs actually live, instead of being pasted into a fixture. This skill would read the packet from there.
- **An e-signature platform's API** (DocuSign, HelloSign) would fire the trigger: a contract moving to "signed" status is what wakes this stage up, so intake starts the moment the deal closes rather than whenever someone remembers to run it.
- **An email-thread parser** (a Gmail API pull of the sales-to-delivery handoff thread) would supply the messy unstructured half, the scope paragraphs and access mentions that never made it into the formal contract.
- **Playwright** would turn a claimed access into a verified one: for a portal or ad account that exposes no API to check against (a client CMS login, an ad-platform seat), a scripted headless log-in attempt confirms whether the credential the packet mentions actually works, so "access granted" in Step 5 means verified-working, not just asserted-in-an-email. A failed log-in becomes an access gap even when the packet says access was "sorted out." Named as an intended integration, not run here.
- **`workspace-provision`** is the direct downstream consumer. The structured record this skill produces is its entire input, and the write of that record into the client book happens through `client-book-sync`, not here (this repo's single-writer rule).
- None of these are wired in. This runs against the Meridian Wellness Clinic fixture in `context/client-book.md` and demonstrates the extraction and gap-detection logic, not a live intake pipeline.

## Step 1: Assemble the Packet As-Is

Gather every piece of the handoff in whatever disordered state it arrived: the contract, any sales-call summary or scope note, the handoff email thread, and any stray access mentions. I don't wait for a clean or complete input (see the messy-input rule in Step 6). I take inventory of what's present and note what's conspicuously absent, because an absence, no signed date anywhere, no access confirmation, is itself a finding.

## Step 2: Extract Scope

Pull what was actually sold. Where the contract is specific, I quote it. Where the contract is vague ("ongoing marketing support") but the email thread is concrete ("Google Ads and Meta management plus a landing page refresh"), I record the concrete version and note that it came from the thread, not the contract. I never invent scope the paperwork doesn't support, and I flag any real disagreement between the two sources instead of silently picking one.

## Step 3: Extract Key Dates

Capture the signed date, the kickoff date if one was promised anywhere in the packet, and any hard deadline already named in the thread (a seasonal campaign that has to be live by a certain date, a report the client expects by a certain day). A promised date that's vague ("kickoff sometime next week") gets recorded as vague, with the exact wording, not resolved into a specific calendar date I made up.

## Step 4: Extract Deliverables

List the concrete, buildable deliverables, not the marketing description of the service. "Paid media management" is a service label; "a Google Ads campaign build, a Meta campaign build, a landing page refresh, and a monthly performance report" is the deliverables list. Each concrete deliverable is what Step 5 then tests for access against.

## Step 5: Detect Access Gaps

For every deliverable from Step 4, ask what account, login, or permission it requires, then check the packet for evidence that access has been granted. Any deliverable whose required access isn't confirmed anywhere in the packet becomes an access gap. This is the deliberate hunt the operating rules call for: the packet will confirm some access loudly, mention some in passing, and leave at least one entirely unsaid, and that unsaid one is the expensive one.

## Step 6: Apply the Messy-Input Rule and Hand Off

Assemble scope, dates, deliverables, and access gaps into one structured record. Anywhere the packet was ambiguous or self-contradicting, the record carries that as an explicit flagged item, not a silently-chosen answer. Then hand the record to `workspace-provision`. Crucially, a flagged access gap does not block the handoff: per `context/decisions-log.md` (2026-04-14), a missing login flags a task on the new client-book row, and everything that doesn't depend on that missing piece still gets built. One incomplete input never stalls the whole onboarding.

## Worked Example (fictional)

**Meridian Wellness Clinic** (just signed, Northbeam Studio's new onboarding account, `context/client-book.md`).

The packet Maya received: a 12-month retainer contract that only said "paid media management and monthly reporting," a scope paragraph forwarded from the sales rep's email thread, and a note that the clinic had "sorted out the access." No clean list confirming what "sorted out" meant.

- **Step 2, Scope:** contract says "paid media management," vague. The email thread is concrete: Google Ads and Meta management, plus a one-off landing page refresh (Northbeam's light web work). I record the concrete platform-level scope, source-tagged to the thread, and flag that the contract itself never named platforms.
- **Step 3, Key dates:** signed 2026-04-11. Kickoff promised "the week of the 14th" in the thread, recorded as that exact phrasing, not pinned to a specific day I invented. No hard external deadline named, so none recorded.
- **Step 4, Deliverables:** a Google Ads campaign build, a Meta campaign build, a landing page refresh, and a monthly performance report.
- **Step 5, Access gaps:** testing each deliverable against the packet, the clinic had granted Meta Business Manager access and shared GA4, but Google Ads account access is nowhere in the packet. The Google Ads campaign build has no account to build in. That's the gap, and it's exactly the one the 2026-04-14 decision was written about: **Google Ads access missing.**
- **Step 6, Hand off:** the structured record goes to `workspace-provision` with the missing Google Ads access carried as a flagged task, not a blocker. The Meta build, the landing page refresh, and the reporting setup all proceed. Onboarding stands up in minutes, and the one missing login becomes a tracked task on Meridian's client-book row instead of a silent time bomb that would have surfaced in week three.

## Rules

- Extract what the packet actually says, in the source's own words where the contract is vague. Never upgrade fuzzy language into confident specifics the paperwork never committed to.
- Hunt access gaps deliberately: every deliverable implies an access, and the one the packet never mentions is the expensive one. Finding it now is the highest-value output of this stage.
- Flag ambiguity and source-disagreement as explicit items. Never silently pick the tidiest reading.
- Produce the record, not the workspace. Creating the task board, folders, and intake email is `workspace-provision`'s job.
- A missing access flags a task, it never blocks the handoff. Everything that doesn't depend on the missing piece still moves forward (`context/decisions-log.md`, 2026-04-14).
- This stage is internal and sends nothing, so it needs no approval gate. The first client-facing move crosses `client-facing-approval-gate` downstream, not here.
