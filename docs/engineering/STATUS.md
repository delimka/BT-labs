# Engineering status

Updated: 2026-12-12. I use this page to separate implemented behavior from planned work and live verification.

## Implemented

| Capability | Evidence | Boundary |
|---|---|---|
| Agent roles and engineering skills | [Roles](../../.claude/agents/) and [skills](../../.agents/skills/) | Roles are instructions coordinated through sessions; automatic role scheduling is planned |
| Claude Code / Codex task runner | [TypeScript source](../../.agents/skills/agent-handoff/src/run-task.ts) | Starts CLI sessions; does not attach to existing editor chats |
| Modular runtime | [Module ownership and dependencies](ARCHITECTURE.md) | CLI, workflow, provider access, processes, quota, terminal events and file state have separate owners; behavior and launch commands are preserved |
| Quota-aware provider selection and handoff | Threshold monitoring, terminal-error classification and provider ordering in the runner | Verified once on 2026-12-14: Claude checkpointed at 99% of its five-hour window and Codex finished the task. One run only; `--start` is a preference the runner may reorder by usage |
| Checkpoints and approval-status handling | Atomic state writes, task status allowlist and fake-CLI regression tests | Narrative handoff still depends on the agent; state checks do not replace CLI/OS permissions |
| Process lifecycle handling | Timeout/grace handling and process-tree termination tests | Only runner-owned child processes; normal OS permission checks still apply |
| Real continuation by another provider | Private task handoffs | I started the replacement session by hand; this was not automatic failover |
| Runner-owned verification of review requests | [V007 studio cases](#v007-studio-verification-2026-12-11), [manifest template](verification/deadline-calendar.manifest.json) | Opt-in per run with `-VerifyManifest`/`-VerifyRoot`; exercised with fake providers, not yet on a real agent task |

[BT-agent-runtime](https://github.com/delimka/BT-agent-runtime) owns runtime development. The studio
consumes a pinned package recorded in [agent-runtime.lock.json](../../agent-runtime.lock.json).
Use the [one-way sync procedure](REPOSITORIES.md) for updates; runtime fixes start upstream.

The runtime is pinned at `93d5cc3fc2b12382db4c4f1f4caecc3e131fa020`: the TypeScript runner and verification,
with isolated quota stop requests and opt-in Codex automatic approval review. Node.js 22.18+ runs it directly; Python is no longer needed to run
or test it. The sync script selects `src/`, `test/` and `package.json` (36 files) and still recognizes the old
Python layout so the update could delete it.

## Quota isolation and Codex approval review (2026-12-11)

Each provider attempt clears the previous attempt's quota stop file before starting. Fake providers that
obey the prompt's stop-file path reproduced false exit 75 outcomes in both fallback directions and after
an ordinary alternate-provider error; the new regressions pass with cleanup in place.

`--codex-mode auto` (also `codex_mode` in private settings and `-CodexMode` in PowerShell) adds
`--approve-for-me` after checking the installed CLI's help. `sandbox` remains the default. Both modes
keep `workspace-write`; unsupported modes and missing capabilities stop the run before the Codex model
starts. Automatic approval review can still refuse an action.

The first real launch exposed a CLI argument conflict before a model started: `--approve-for-me` cannot
be combined with `--sandbox`. Correction `93d5cc3` uses only the auto flag, which selects workspace-write,
and teaches the fake CLI to reject the invalid pair. The regression failed four tests before the fix
and passed all 13 focused tests afterward.

On 2026-12-12 I reran the corrected studio snapshot: **114 tests passed, 2 platform skips**. Independent
source QA passed with the same counts, source type checking passed, and all 36 snapshot files match the
pinned commit. A real subscription-backed Codex 0.177.3 run in auto mode installed a pinned dependency,
passed the app checks and made a local task-branch commit. Automatic approval review allowed the install,
build-cache writes and local Git operations without rejection. The app's 223 tests and both TypeScript
checks passed again in the parent session. Its merged Android release manifest was generated and checked;
no exact-alarm or advertising permissions were present. The app task remains in progress. Successful
continuation after a real quota switch and notification delivery remain unverified.

## TypeScript runtime adoption (2026-12-11)

Command, from `.agents/skills/agent-handoff/`: `node --test "test/**/*.test.ts"`. The snapshot suite passed
**103 tests on Windows / Node 24.19.0** (2 skipped: symbolic links not permitted for this account; a
POSIX-only signal test). Upstream CI for the same commit passed on Windows and Ubuntu with Node 22.18 and 24.

The V007 studio cases below were rerun on this snapshot with the same app checks and fake providers, and gave
the same results: valid review `review_verified` with all 4 checks passed; `--check-evidence` 0, 1 after an
app edit, 0 once reverted; a failing jest probe blocked the task (`verification_failed`, no switch); an
owner-approval stop ran no checks. `run-task.ps1 -DryRun` with `-VerifyManifest` and `-VerifyRoot` printed
both provider commands; without `-VerifyRoot` it refused. The app repository was unchanged afterwards.

The sections below record the Python runtime as it was tested at the time.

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

## V007 studio verification (2026-12-11)

Snapshot suite after adoption: **103 tests passed on Windows / Python 3.11.0** (2 skipped: symbolic links
not permitted for this account; a POSIX-only signal test). Upstream CI for the same commit passed on
Windows and Ubuntu with Python 3.10 and 3.13.

Trusted checks for Deadline Calendar (`C:/dev/bt-deadline-calendar`): both TypeScript configurations,
`expo lint` and jest, called through `node` without package scripts. The real manifest lives outside this
repository and the app repository (`%USERPROFILE%/.bt-labs/verification/deadline-calendar.json`); the
[template](verification/deadline-calendar.manifest.json) is identical. On the current app code all four
passed (jest: 15 suites, 204 tests) and left the app repository unchanged.

Studio cases, run through this repository's runtime snapshot with a copy of task 006 in a temporary
workspace, the real app repository as `--verify-root` and fake providers (no model calls):

| Case | Result |
|---|---|
| Valid review request | Exit 0, task `review`, checkpoint `review_verified`, all 4 checks passed |
| Evidence re-check on unchanged code | `--check-evidence` exit 0 |
| Stale fingerprint (untracked file added to the app after checks) | `--check-evidence` exit 1: changed after checks; exit 0 again once removed |
| Failed check (agent claims success but leaves a failing jest test) | Exit 1, task `blocked`, `verification_failed`, `unit` failed, no provider switch |
| Owner-approval stop | Exit 0, task `waiting_for_approval`, no checks run |

`run-task.ps1 -DryRun` with `-VerifyManifest` and `-VerifyRoot` on task 006 validated the manifest and
printed the provider commands without state changes; without `-VerifyRoot` it refused, as intended.
Not yet done: a real Claude/Codex session on an approved task with verification enabled, and owner review
of these outcomes.

## Planned

Phases 2-5 in the [roadmap](../../ROADMAP.md) are planned: validated handoffs, bounded Developer / QA
execution, task-level evaluations and a local MCP interface.

I have not yet measured real-agent task success against a baseline, demonstrated sustained external-team
adoption or established a quantified time-saving claim. Passing subprocess tests is useful evidence of
runner behavior, not proof of those outcomes.

## Public and private material

Code, reusable roles/skills, this roadmap, architecture and summarized validation are public. Live task
handoffs, internal app documents, budgets, approval records, personal notes, account configuration and raw
logs stay local. Event fixtures in the test package use synthetic identifiers and contain no credentials.
