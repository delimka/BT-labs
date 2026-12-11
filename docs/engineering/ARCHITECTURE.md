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

The [entry point](../../.agents/skills/agent-handoff/scripts/run_task.py) delegates to a local Python package:

| Module | Responsibility |
|---|---|
| [cli.py](../../.agents/skills/agent-handoff/scripts/agent_handoff/cli.py) | Parse options and handle command-line errors |
| [application.py](../../.agents/skills/agent-handoff/scripts/agent_handoff/application.py) | Coordinate one task, provider attempts, checkpoints and stopping gates |
| [providers.py](../../.agents/skills/agent-handoff/scripts/agent_handoff/providers.py) | Locate CLIs, check subscription authentication and permission modes, build invocation arguments |
| [processes.py](../../.agents/skills/agent-handoff/scripts/agent_handoff/processes.py) | Run child processes, monitor quota stop requests and terminate owned process trees |
| [state.py](../../.agents/skills/agent-handoff/scripts/agent_handoff/state.py) | Workspace paths, atomic writes, task fields, initialization, checkpoints and locking |
| [quota.py](../../.agents/skills/agent-handoff/scripts/agent_handoff/quota.py) | Usage parsing, observations/cache, reset handling, thresholds and provider ordering |
| [events.py](../../.agents/skills/agent-handoff/scripts/agent_handoff/events.py) | Classify terminal outcomes without mistaking tool/transient errors for subscription quota |

```mermaid
flowchart LR
    CLI[CLI] --> App[Application]
    App --> Providers[Providers]
    App --> Processes[Processes]
    App --> Quota[Quota]
    App --> State[State]
    Processes --> Events[Terminal events]
    Processes --> Quota
    Processes --> State
    Quota --> State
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

The runner originated in [BT-agent-handoff](https://github.com/delimka/BT-agent-handoff), based on commit
[`00c6c3a`](https://github.com/delimka/BT-agent-handoff/commit/00c6c3a). The failure-classification fix and
module split developed here are also included in standalone
[`178f590`](https://github.com/delimka/BT-agent-handoff/commit/178f590). All 17 shared package files match
that committed version. An ordinary error after a quota stop request must remain an error rather than
trigger provider fallback; that regression stays covered through the refactor.

Updates between the repositories need a reviewed integration and package comparison. A distribution
includes the skill instructions, template, agent metadata,
runner guide, entry scripts, complete `scripts/agent_handoff/` package and sanitized fixtures. Repository
metadata, local settings and run logs are not part of it. I run the distributed copy's tests after changes.

The next architectural changes are specified in the [roadmap](../../ROADMAP.md). They will add one task
engine used by the CLI and, later, MCP tools rather than separate implementations of the same rules.
