# Client-Facing Approval Gate

**Status:** Policy (Layer 1). Read by `.claude/skills/client-facing-approval-gate/SKILL.md`.
**Owner:** Client Management OS.

## Purpose

Nothing that leaves the building, an email, a WhatsApp, a Slack message to the client, a
specialist hand-off, a media-touching action, reaches its destination without a human
approving it first. This is the single gate every other skill's output passes through before
it becomes real.

## No confidence exception

There is no score, no draft-quality check, no "this one's routine" exemption that skips this
gate. An early design draft proposed auto-sending high-confidence save-plays; it was vetoed
before it shipped, because confidence in a draft's quality is not the same question as whether
a human should own the decision to send it. See `context/decisions-log.md`, 2026-03-19. Every
draft, no matter how good, waits for Maya.

## What crosses this gate

Every output of `handoff_intake.md` through `approval_pack.md` that touches the client or a
specialist directly: the intake email, the weekly client update, the save-play note, the
re-engagement message, the escalation, the specialist hand-off. Internal-only artifacts (an
internal Slack summary, a run note) don't need this gate; the moment content is meant for
someone outside the operating team, it does.

## Rejection handling

A rejected draft doesn't vanish. It's logged with whatever reason Maya gave, held in
`client_book_sync.md`'s record for that account, and fed to `learning_loop.md`. A pattern of
rejections on the same kind of draft is a signal the drafting logic upstream needs adjusting,
not a signal to try sending it differently next time without understanding why it was rejected.

## What this gate does not do

It does not draft, edit, or improve the content it's gating. It approves or holds what it's
given. Improving a draft that keeps getting rejected is `learning_loop.md`'s job, feeding back
into whichever stage produced it.
