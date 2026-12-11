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

The [runner source](../../.agents/skills/agent-handoff/scripts/run_task.py) contains:

| Function | Responsibility |
|---|---|
| `check_environment`, `check_subscription` | Refuse configurations that can route execution to metered APIs; check CLI login |
| `invocation` | Build explicit Claude/Codex CLI arguments and retain permission checks |
| `frontmatter`, `task_state` | Read task state and update supported fields |
| `checkpoint`, `atomic_write` | Save run state and update the generated handoff block |
| `usage_from_event`, `observed_usage` | Parse reported quota events and cached observations |
| `order_providers`, `over_threshold` | Choose a provider and check the usage threshold |
| `execute`, `terminate_tree` | Run a child process, request a checkpoint and stop its process tree when needed |
| `run` | Coordinate attempts and preserve stopping statuses |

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

The maintained runner is [BT-agent-handoff](https://github.com/delimka/BT-agent-handoff). The snapshot here
starts from commit [`00c6c3a`](https://github.com/delimka/BT-agent-handoff/commit/00c6c3a), with a local
failure-classification fix in `run_task.py` and its regression test in `test_run_task.py`: an ordinary error
after a quota stop request must remain an error rather than trigger provider fallback. The standalone
repository has not received that local patch yet.
When updating it, I copy only the skill instructions, template, agent metadata, runner guide, scripts and
sanitized fixtures, then run the copied suite. Repository metadata, local settings and run logs are not
part of the snapshot.

The next architectural changes are specified in the [roadmap](../../ROADMAP.md). They will add one task
engine used by the CLI and, later, MCP tools rather than separate implementations of the same rules.
