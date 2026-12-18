# Agent runs: set up and run

How to give a project the studio's skills, configure the agent runtime, and run a task so that Claude Code and
Codex take turns: when one provider's usage limit is near, the runtime asks the agent to checkpoint and the other
provider continues from the same task file and handoff.

Details of every option: the runtime's `references/runner.md`. This page is the order of steps.

## 1. Requirements

- Node.js 22.18 or later, Git, Python 3.11 or later (for the installer).
- Claude Code and Codex CLIs installed and signed in with subscriptions (`claude` with a claude.ai login, `codex`
  with a ChatGPT login). The runtime refuses API keys and metered logins (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`,
  Bedrock/Vertex switches) so a run can never be billed per call.

## 2. Install the studio into a project

From the project's folder (a Git repository):

```sh
python <path-to-BT-labs>/scripts/install_studio.py .
```

This copies skills (`.agents/skills/` for Codex, `.claude/skills/` for Claude Code), roles (`.claude/agents/`),
`.agents/BEST_PRACTICES.md`, vendored skills, the law cache tool the legal, finance and sales skills use
(`scripts/law_cache.py`; its cache folder `knowledge/` is Git-ignored) and the runtime (`.agents/skills/agent-handoff/`).
It creates `AGENTS.md` and `CLAUDE.md` if missing, writes `studio.lock.json`, and runs the runtime's `--init`, which
creates `docs/HANDOFF.md` and Git-ignores it together with `docs/.agent-runs/`. Commit the installed files.

Later, after the studio changes: `python <path-to-BT-labs>/scripts/install_studio.py . --update`.

## 3. Configure

Below, `RUNTIME` is `.agents/skills/agent-handoff/src/run-task.ts` in the project (or `src/run-task.ts` in a
checkout of the runtime repository).

**Which CLIs** (only when `PATH` finds the wrong version): `docs/agent-runner.local.json`, Git-ignored:

```json
{ "claude_cli": "C:/path/to/claude.exe", "codex_cli": "C:/path/to/codex.ps1" }
```

**Permissions: one agent config for both providers.** Keep it outside the folders agents may edit (an agent can
otherwise widen its own permissions for the next run), for example `~/agent-config/developer.json`:

```json
{
  "schema": "bt-agent-config/0",
  "name": "developer",
  "providers": ["codex", "claude"],
  "order": "start",
  "quota_threshold": 0.85,
  "permissions": { "approval": "edits", "network": "closed", "write_dirs": ["C:/path/to/app-repository"] }
}
```

- `providers`: the order to try; one provider means no switching.
- `approval`: `edits` (file edits only, the safe default) or `auto` (each provider's automatic approval review).
- `network`: `closed` (Codex sandbox without network; Claude without web tools) or `allowed` (tasks that need
  package installs or web research).
- `write_dirs`: other repositories the agent may change, relative to the config file or absolute.
- `quota_threshold`: used share of a 5-hour or weekly window at which the run moves to the other provider.

Without `--profile` the same settings come from flags (`--start`, `--network`, `--write-dir`, ...).

**Check the setup** (no model is called):

```sh
node RUNTIME --doctor                                  # both logins and permission modes
node RUNTIME --task <task.md> --profile <config> --dry-run   # the exact commands each provider would get
```

## 4. Write the task

A Markdown file inside the workspace with unquoted front matter; the runtime starts only from `todo`,
`in_progress` or `waiting_for_quota`:

```markdown
---
status: todo
provider: none
---

# 007 - Live run view

## Acceptance criteria
- [ ] ...

## Handoff
- **Done:**
- **Next steps:**
- **How to verify:**
```

Name the branch to work on and the checks to run in the task, so the agent and the reviewer use the same ones.

## 5. Run

```sh
node RUNTIME --task <task.md> --profile <config>
node RUNTIME --task <task.md> --profile <config> --start claude   # another first provider from the config
```

Task files in one repository and code in another (the studio's layout): run from the repository with the task
files and list the code repository in `write_dirs`. On Windows, `scripts/run_task.ps1` in the runtime folder
does the same (`-Task`, `-AgentConfig`, `-Start`, `-WriteDir`, ...).

What happens:

1. The first provider works on the task. The runtime watches its reported usage.
2. At the threshold it writes `quota-threshold.txt` in the run folder; the prompt tells the agent to finish its
   step, update the task's handoff, set `waiting_for_quota` and stop. After the grace period (15 minutes by
   default) the runtime stops it.
3. The runtime prints `switch: codex stopped (seven_day 88% used ...); claude continues.` and starts the other
   provider on the same task file and handoff.
4. The run ends when the agent sets a gate (`review`, `waiting_for_approval`, ...), fails, or both providers are
   out of usage (exit code 75, task `waiting_for_quota`).

## 6. Watch and resume

- Each run has a folder `docs/.agent-runs/<run id>/` with `events.jsonl` (start, progress, usage, switch,
  finish), each provider's raw output and prompt, and `state.json`. `docs/HANDOFF.md` gets the run summary.
- Follow a run: `Get-Content docs/.agent-runs/<run id>/events.jsonl -Wait` (PowerShell) or `tail -f`.
- Resume after both providers ran out: run the same command again when a window resets; the task is at
  `waiting_for_quota` and continues from its handoff.
- Never run an agent by hand on the same task while the runtime runs it. A crash can leave
  `docs/.agent-runs/runner.lock`; check its PID before deleting it.

## 7. Runs from the backlog app

The backlog app (BT-backlog) starts the same runtime for a task and shows its events, including runs started
from the command line. In its `backlog.config.json` (or on its Settings page):

- `api.runtimeEntry`: the runtime's `src/run-task.ts`, absolute path.
- `api.agentProfile`: the agent config from step 3, absolute path (optional).
- `api.runTimeoutSeconds`: time limit per provider attempt (optional).

The project's repository must have had the runtime's `--init` (step 2 does it). Start a run from the task page or
with `POST /tasks/:id/runs {"provider": "codex"}`; the app's README and `docs/settings.md` list every setting.
