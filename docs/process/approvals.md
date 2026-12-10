# Approvals

Approvals are plain files in `approvals/`, so they are versioned, searchable and readable by any agent or provider.

## Requesting an approval (agents)

1. Copy `docs/templates/approval-request.md` to `approvals/<yyyy-mm-dd>-<gate>-<slug>.md`
   (for example `approvals/2026-12-15-G1-shift-planner.md`).
2. Fill in the summary, options, recommendation and links to the evidence.
3. Leave `decision: pending`.
4. Set the related task or idea to status `waiting_for_approval` and stop working on it.

Keep the request short. The Founder should be able to decide in under five minutes.

## Deciding (Founder)

Edit the file:

- Set `decision:` to `approved`, `rejected` or `changes_requested`.
- Write any conditions or comments in the `## Founder decision` section.

Agents check `approvals/` at the start of every session and continue work that was approved.

## Planned: Telegram approvals (Stage 2)

A Telegram bot will send each new approval request to the Founder with Approve / Reject / Request changes
buttons and an optional comment. The bot writes the decision back into the approval file, so the file stays
the source of truth. Details in `docs/roadmap.md`.

## Listing pending approvals

```bash
grep -l "decision: pending" approvals/*.md
```
