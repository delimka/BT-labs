# Engineering status

Updated: 2026-12-11. I use this page to separate implemented behavior from planned work and live verification.

## Implemented

| Capability | Evidence | Boundary |
|---|---|---|
| Agent roles and engineering skills | [Roles](../../.claude/agents/), [skills](../../.agents/skills/) and [case study](../../CASE_STUDY.md) | Roles are instructions coordinated through sessions; automatic role scheduling is planned |
| Claude Code / Codex task runner | [Python source](../../.agents/skills/agent-handoff/scripts/run_task.py) | Starts CLI sessions; does not attach to existing editor chats |
| Modular runtime | [Module ownership and dependencies](ARCHITECTURE.md) | CLI, workflow, provider access, processes, quota, terminal events and file state have separate owners; behavior and launch commands are preserved |
| Quota-aware provider selection and handoff | Threshold monitoring, terminal-error classification and provider ordering in the runner | A real quota-triggered automatic account-to-account switch remains unverified |
| Checkpoints and approval-status handling | Atomic state writes, task status allowlist and fake-CLI regression tests | Narrative handoff still depends on the agent; state checks do not replace CLI/OS permissions |
| Process lifecycle handling | Timeout/grace handling and process-tree termination tests | Only runner-owned child processes; normal OS permission checks still apply |
| Real continuation by another provider | [Case study](../../CASE_STUDY.md) | I started the replacement session by hand; this was not automatic failover |

[BT-agent-runtime](https://github.com/delimka/BT-agent-runtime) owns runtime development. The studio
consumes a pinned package recorded in [agent-runtime.lock.json](../../agent-runtime.lock.json).
Use the [one-way sync procedure](REPOSITORIES.md) for updates; runtime fixes start upstream.

This update changes repository ownership, naming, sync tooling and backlog. The Verification Engine is
still planned. Test suites were not run for this update; the results below describe earlier runtime code.

## Validation recorded on 2026-12-11

Command, from the repository root:

```sh
python -B -m unittest discover -s .agents/skills/agent-handoff/scripts -p "test_*.py"
```

The synchronized baseline passed **58 tests on Windows with Python 3.11.0**. The suite uses fake local CLI
processes and sanitized event fixtures. It does not call a model or require a subscription account.

An initial run inside a restricted execution sandbox failed
`test_agent_ignoring_stop_request_is_stopped_after_grace`: the sandbox denied process-tree termination.
A focused probe reproduced that permission denial. Running the unchanged suite with normal local process
permissions passed all 58 tests. This did not change the runner's agent permission modes.

The earlier snapshot in this repository passed 41 tests before synchronization. The additional tests and
threshold code already existed in the maintained runner; synchronizing them does not implement any phase
of the new roadmap.

During this publication review, QA found that an ordinary permission failure after a live quota stop
request could be relabelled as quota exhaustion, starting another provider and hiding the failure. A new
deterministic regression failed against the synchronized baseline and passed after the local fix. The
runner now distinguishes deliberate grace termination and cooperative quota checkpoints from ordinary
terminal failures.

**The patched suite passed all 59 tests on Windows / Python 3.11.0**, using the command above with normal
local process permissions. The targeted regression failed before the fix and passed afterward.

After the module split, **all 60 tests passed on Windows / Python 3.11.0**. All 59 original tests retain
their assertions; the added test copies the complete skill, initializes a workspace and exercises fake
provider fallback from another working directory. CLI help is unchanged from the pre-refactor entry
point. The 33 original functions each have one owner; only the initialization template's relative path
needed adjustment after moving its module. Imports are acyclic and no runtime dependency was added.

The [GitHub Actions workflow](../../.github/workflows/runner-tests.yml) runs the copied suite on Windows /
Python 3.10 and Ubuntu / Python 3.13 without model calls. Its actual run results are visible under
[Actions](https://github.com/delimka/BT-labs/actions/workflows/runner-tests.yml); local test results do not
establish that a remote run has passed.

## Planned

All five phases in the [roadmap](../../ROADMAP.md) are planned: runner-owned verification, validated
handoffs, bounded Developer / QA execution, task-level evaluations and a local MCP interface.

I have not yet measured real-agent task success against a baseline, demonstrated sustained external-team
adoption or established a quantified time-saving claim. Passing subprocess tests is useful evidence of
runner behavior, not proof of those outcomes.

## Public and private material

Code, reusable roles/skills, this roadmap, architecture and summarized validation are public. Live task
handoffs, internal app documents, budgets, approval records, personal notes, account configuration and raw
logs stay local. Event fixtures in the test package use synthetic identifiers and contain no credentials.
