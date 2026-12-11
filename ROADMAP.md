# Agent engineering roadmap

I want to make the existing BT Labs workflow easier to verify and recover. The current runner starts one
approved task, records its state and can try another provider when quota is exhausted or near a configured
threshold. The next steps add checks around the work those agents produce.

This is a plan. All five phases below are **planned**, not implemented by publishing this document.
The current implementation and its verification limits are in [Engineering status](docs/engineering/STATUS.md).

## Sequence

The preparation step is a modular runtime: a small entry script with separate CLI, application, provider,
process, state, quota and terminal-event modules. This keeps the current behavior while giving the phases
below clear implementation owners. See the [architecture](docs/engineering/ARCHITECTURE.md).

| Phase | Deliverable | Depends on | Status |
|---|---|---|---|
| 1 | Runner-owned verification gate | Current runner | Planned |
| 2 | Validated handoff and recovery | Phase 1 | Planned |
| 3 | Bounded Developer / QA workflow | Phases 1-2 | Planned |
| 4 | Traces and task-level evaluations | Basic events from phase 1; full workflow from phase 3 | Planned |
| 5 | Local MCP tools for the same task engine | Phases 1-4 | Planned |

I will start with the verification gate and a small set of failure cases. Each phase should leave a
working, reviewable step. App delivery remains the main use case; I am not building a separate hosted
orchestration service for this plan.

## 1. Runner-owned verification gate

**Problem:** a successful CLI exit or an agent saying "tests pass" does not establish that the current
working tree passed the required checks.

Work:

- [ ] Define a versioned verification manifest for each approved task: command arguments, working directory,
  timeout and required result. Read the manifest from an owner-controlled source; agent edits cannot silently
  change what counts as success.
- [ ] Execute checks from the runner with explicit argument lists and bounded output. Preserve full failures
  privately and produce a concise report. Stop the check process tree on timeout.
- [ ] Bind each result to the task, run and source-tree revision, including uncommitted changes. A later edit
  invalidates the previous result.
- [ ] Permit transition to review only after required checks pass. Preserve custom/approval stop statuses.
  A failed check records the failure and stops; bounded repair automation comes in phase 3.
- [ ] Emit the basic check-started/check-finished events needed by phase 4.

Completion evidence:

- An agent exits successfully while a required test fails; the task does not become verified.
- Failed, timed-out, missing and stale checks all prevent a verified result.
- A passing test run is tied to the exact tree checked. Human acceptance of requirements remains separate.
- Approval stops survive verification failures and quota events.

## 2. Validated handoff and recovery

**Problem:** narrative notes can be stale or omit a changed file when a process stops unexpectedly.

Work:

- [ ] Add a versioned handoff record alongside the human-readable note: task/run ID, repository, branch,
  commit, dirty-file summary, completed checks, outstanding blockers and next action.
- [ ] Validate fields, workspace paths and source-tree identity before another provider starts.
- [ ] Record intent and outcome for runner-controlled actions. Use stable IDs to recognize completed actions
  and avoid replaying them during recovery.
- [ ] Inspect surviving child processes and stale locks without killing unrelated work. If ownership or
  state is uncertain, stop with an actionable diagnostic.
- [ ] Keep old handoffs readable or provide an explicit migration path. Reject corrupt records safely.

Completion evidence:

- Interrupt a controlled run before and after a checkpoint; recovery identifies the correct next step.
- A completed runner action is not repeated; incomplete/uncertain actions require diagnosis.
- Changed files and uncommitted owner work survive the handoff.
- Corrupt records, a mismatched repository and stale verification results are detected before resuming.

## 3. Bounded Developer / QA workflow

**Problem:** the role workflow is currently coordinated through sessions and written instructions. The
runner does not yet execute the complete Developer / QA / repair sequence.

Work:

- [ ] Define permitted transitions for one approved task: development, verification, QA, repair and review.
  Role selection and provider selection remain separate decisions.
- [ ] Give the QA session the requirements, diff and check evidence, with findings in a validated format.
- [ ] Return concrete findings to a repair session within the same approved scope. Set an explicit retry
  cap; exhausting it stops with evidence for a human.
- [ ] Preserve every owner decision and approval stop. Ordinary build, auth, permission and network failures
  must not be relabelled as subscription quota failures.
- [ ] Use sequential sessions by default. Any parallel work must have disjoint ownership and stay within the
  studio's concurrency limit.

Completion evidence:

- A controlled defect goes through developer, failing check/QA finding, repair and re-verification.
- A repeated failure reaches the configured stop instead of an unbounded loop.
- A QA rejection cannot be converted to approval by changing providers.
- No publish, merge or spending action is inferred from a technical check passing.

## 4. Traces and task-level evaluations

**Problem:** subprocess tests establish runner behavior. They do not measure whether real agents finish a
task correctly, or whether a workflow change improves the result.

Work:

- [ ] Version a structured event format: run/task IDs, provider/CLI version, role, status changes, check
  results, tool failures, durations and reported usage. Preserve unknown metrics as unknown.
- [ ] Redact secrets and personal data before writing shareable reports. Keep raw prompts and run logs
  private by default.
- [ ] Build a small evaluation set with manually checked expected outcomes: successful tasks, broken tests,
  interruptions, stale state, approval stops and repeated actions.
- [ ] Record a baseline and repeat runs with the same task/configuration. Reserve cases that are not used
  to tune the workflow; include failures and false positives in the report.
- [ ] Compare task completion, check correctness, recovery success, retries and elapsed time. Report tokens
  only where the provider exposes them; do not convert subscription usage into invented API costs.
- [ ] Keep fake-CLI tests, injected-failure demonstrations and real-provider runs clearly labelled.

Completion evidence:

- A reproducible report states the dataset version, source commit, configuration and number of runs.
- A deliberately introduced regression is detected against the baseline.
- Missing telemetry does not become a zero-cost or zero-error result.
- A shared example contains no credentials, personal paths or private product details.

## 5. Local MCP interface

**Problem:** agents currently work mostly through files and shell commands. A typed interface could make
task operations easier to validate and inspect.

Work:

- [ ] Expose the existing task engine through a local MCP server; keep state and business rules in one
  implementation shared with the runner.
- [ ] Start with narrow tools such as `get_task`, `get_check_results`, `record_handoff` and `request_approval`.
  The agent can request a decision; it cannot grant itself approval.
- [ ] Validate tool arguments, paths, task versions and status transitions. Add timeouts and explicit errors.
- [ ] Detect stale writes and repeated requests with version checks and stable request IDs.
- [ ] Test malformed calls, workspace escape attempts, denied operations and instructions embedded in task
  content. Treat retrieved content as data, not permission.
- [ ] Document permission boundaries. MCP alone does not prevent bypass through another shell or file tool;
  any claimed enforcement also needs the corresponding CLI/OS restrictions.

Completion evidence:

- An agent reads a task, runs the approved workflow and requests review through typed tools.
- Invalid, stale and unauthorized requests fail without mutating state.
- Repeating an accepted request does not duplicate its side effect.
- Tool traces explain which operation ran, against which task version and with which result.

## Evidence I will publish as the work progresses

For each completed phase I will link the implementation commit, reproducible checks and one failure/fix
example from the [status page](docs/engineering/STATUS.md). A short demo should show an actual task moving
through the workflow. Simulated failures will be labelled as simulated.

Later, I want to test the setup with other developers and record repeated use and manual-versus-assisted
completion time. That would be new adoption evidence; publishing a repository alone does not establish it.

The work uses local infrastructure and existing CLI subscriptions. Real-model evaluations consume their
usage allowance. No additional paid model API or hosting is part of this plan.
