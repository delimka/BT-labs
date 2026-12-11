# Architecture

I keep the task state in files and use a Python runner to start a provider. The full role workflow is
coordinated by the main agent session today; automatic Developer / QA scheduling is planned.

```mermaid
flowchart TD
    Owner[Owner chooses a task] --> Task[Task file and shared handoff]
    Task --> Runner[Python runner]
    Runner --> Login[Check subscription login and permissions]
    Login --> Provider[Start Claude Code or Codex CLI]
    Provider --> Files[Work on the approved task]
    Provider --> Logs[Private stdout, stderr and run state]
    Logs --> Usage[Read reported quota usage]
    Usage --> Stop[Request checkpoint at threshold]
    Stop --> Alternate[Try the alternate provider if task remains resumable]
    Alternate --> Task
    Provider --> Gate[Review or approval status stops the runner]
```

## Code map

The [entry point](../../.agents/skills/agent-handoff/src/run-task.ts) delegates to three TypeScript layers; Node.js 22.18+ runs them directly.
Imports point one way: `runner` -> `verification` -> `common` (enforced by `test/layers.test.ts`).

`runner/`, the task workflow:

| Module | Responsibility |
|---|---|
| [cli.ts](../../.agents/skills/agent-handoff/src/runner/cli.ts) | Parse options and handle command-line errors |
| [application.ts](../../.agents/skills/agent-handoff/src/runner/application.ts) | Coordinate one task, provider attempts, checkpoints and stopping gates |
| [providers.ts](../../.agents/skills/agent-handoff/src/runner/providers.ts) | Locate CLIs, check subscription authentication and permission modes, build invocation arguments |
| [processes.ts](../../.agents/skills/agent-handoff/src/runner/processes.ts) | Run a provider process and monitor quota stop requests |
| [state.ts](../../.agents/skills/agent-handoff/src/runner/state.ts) | Workspace paths, task fields, review requests, initialization, checkpoints and locking |
| [quota.ts](../../.agents/skills/agent-handoff/src/runner/quota.ts) | Usage parsing, observations/cache, reset handling, thresholds and provider ordering |
| [events.ts](../../.agents/skills/agent-handoff/src/runner/events.ts) | Classify terminal outcomes without mistaking tool/transient errors for subscription quota |

`verification/`, trusted checks for a review request:

| Module | Responsibility |
|---|---|
| [gate.ts](../../.agents/skills/agent-handoff/src/verification/gate.ts) | Run the checks for one review request and decide from fresh evidence |
| [manifest.ts](../../.agents/skills/agent-handoff/src/verification/manifest.ts) | Load and validate the owner's check list; refuse agent-editable locations |
| [executor.ts](../../.agents/skills/agent-handoff/src/verification/executor.ts) | Run one check without a shell, with timeout and output limit |
| [fingerprint.ts](../../.agents/skills/agent-handoff/src/verification/fingerprint.ts) | Hash the Git state the checks examined |
| [report.ts](../../.agents/skills/agent-handoff/src/verification/report.ts) | Write and validate versioned evidence |

`common/`, shared infrastructure that knows no tasks, providers or checks: [files.ts](../../.agents/skills/agent-handoff/src/common/files.ts) (atomic writes, timestamps), [processes.ts](../../.agents/skills/agent-handoff/src/common/processes.ts) (process groups, tree termination), [paths.ts](../../.agents/skills/agent-handoff/src/common/paths.ts), [digest.ts](../../.agents/skills/agent-handoff/src/common/digest.ts), [json.ts](../../.agents/skills/agent-handoff/src/common/json.ts) and [executables.ts](../../.agents/skills/agent-handoff/src/common/executables.ts).

```mermaid
flowchart LR
    CLI[CLI] --> App[Application]
    App --> Providers[Providers]
    App --> Processes[Processes]
    App --> Quota[Quota]
    App --> State[State]
    App --> Gate[Verification gate]
    Processes --> Events[Terminal events]
    Processes --> Quota
    Gate --> Checks[Manifest, executor, fingerprint, report]
    Processes --> Common[common]
    State --> Common
    Quota --> Common
    Checks --> Common
```

The application owns the workflow. Supporting modules do not import the application or command-line
entry point. Each function has one implementation; the entry point does not re-export the former
monolithic helper API. Tests import the module that owns the behavior they check.

## Boundaries

The runner manages only processes it starts. It does not attach to an existing VS Code or terminal chat.
The alternate provider starts a new session and reads the task/handoff files; live conversation state is
not transferred.

Each provider is tried at most once in a run. A normal build, authentication, permission or network failure
stops for diagnosis. Review and approval statuses also stop the run. A CLI exiting successfully is not
proof that the work meets acceptance criteria.

The CLI sandbox and permission settings remain responsible for tool access. Task-state checks are not a
replacement for those boundaries. An owner-approved task does not authorize publication or other actions
outside its scope.

## Source ownership

[BT-agent-runtime](https://github.com/delimka/BT-agent-runtime) is the source of runtime code.
The studio keeps a commit-pinned copy under `.agents/skills/agent-handoff/`; the
[lock file](../../agent-runtime.lock.json) records its source and file hashes.

Use [scripts/sync_agent_runtime.py](../../scripts/sync_agent_runtime.py) to adopt a reviewed runtime commit.
It reads committed package files and checks local modifications before writing. Do not maintain a second
runtime implementation here. See [repository ownership](REPOSITORIES.md) for the update procedure.

The runtime [roadmap](https://github.com/delimka/BT-agent-runtime/blob/main/ROADMAP.md) owns verification,
recovery and the future MCP server. The [studio roadmap](../../ROADMAP.md) owns role policy and integration.
