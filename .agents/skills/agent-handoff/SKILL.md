---
name: agent-handoff
description: Maintain shared project state across coding agents and resume a task with Claude Code or Codex CLI when a subscription reaches its usage limit. Use for provider handoffs and reusable local task runners.
---

# Agent handoff

Keep one shared project handoff alongside existing task files. Read it before choosing work; update it after
a meaningful change. Identify current work, the last verified result, pending decisions and the next concrete
command. Task files retain detailed acceptance criteria and evidence. A handoff provides context, not approval
to publish, spend money or expand an assignment.

For a new workspace use `assets/HANDOFF.md`. Preserve an existing document and its format. Keep personal paths,
project state and run logs outside a distributed skill package.

For automatic Claude/Codex fallback, read [references/runner.md](references/runner.md) and use
`scripts/run_task.py`. It runs installed CLIs, requires subscription authentication, preserves permission
checks, and tries each provider at most once. Switch only after a provider quota failure. Ordinary build,
authentication, permission and network failures require diagnosis rather than another agent retrying them.

Update the narrative sections of the shared document; leave its generated `agent-run` block to the runner.
After switching providers inspect existing changes and surviving background processes before repeating work.
Never report a previous agent's test result as a test you ran yourself.

The runner does not attach to an already open interactive terminal. Start a task through it to enable
automatic fallback. Manual continuation uses the same documents.

The folder is the reusable package: instructions, template, runner and tests. To package it:

1. Delete `scripts/__pycache__/` and any `*.pyc` file. Compiled caches embed the absolute path of the
   machine that ran the tests. Run the tests with `python -B` to avoid creating them.
2. Archive only `SKILL.md`, `agents/`, `assets/`, `references/` and `scripts/*.py`/`scripts/*.ps1`. Exclude
   `__pycache__`, `*.pyc`, customer handoffs, tasks, run logs, local runner settings, CLI account configuration
   and credentials.
3. List the archive and search it for usernames, home-directory paths and email addresses before sharing.
