# Handoff Protocol

Subscriptions run out mid-task. Sessions end. Context windows fill up. The protocol below makes sure any agent,
on any provider, can continue any task from the files alone.

## Task statuses

| Status | Meaning |
|---|---|
| `todo` | Ready to be picked up |
| `in_progress` | An agent is working on it |
| `review` | Implementation finished, waiting for QA |
| `blocked` | Cannot continue; the reason is in the handoff |
| `waiting_for_approval` | Waiting for a Founder decision in `approvals/` |
| `waiting_for_quota` | Provider hit its usage limit; continue on the other provider or later |
| `done` | Accepted by QA |

## Rules

1. **Before starting:** read the task file, its `## Handoff` section and the linked PRD.
2. **While working:** update the handoff after each meaningful step, not only at the end.
   If the session dies, the last update must still be useful.
3. **Before stopping:** for any reason, the handoff must answer:
   - What is done (with commit hashes or file paths).
   - What is in progress and how far it got.
   - What is next, as concrete steps.
   - How to verify the current state (commands to run).
   - Open questions or blockers.
4. Record the provider that last worked on the task (`claude` or `codex`) in the front matter.

## Switching providers

When Claude Code reports a usage limit:

```bash
# Continue the same task with Codex
codex exec "Read AGENTS.md, then continue products/<slug>/tasks/NNN-name.md from its Handoff section."
```

When Codex reports a usage limit:

```bash
claude -p "Read CLAUDE.md, then continue products/<slug>/tasks/NNN-name.md from its Handoff section."
```

Both tools read the same rules (`AGENTS.md`) and the same task files, so the work continues where it stopped.
