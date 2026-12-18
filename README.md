# BT Labs

I'm building BT Labs, a small software studio where I use Claude Code and Codex to research, build and test
web applications, and to draft the business side too: proposals, documents, outreach. I set the direction,
review the results and make the release decisions. AI agents do much of the work; I keep their tasks, checks
and handoffs in files so the work can survive a session ending.

This repository is the open-source operating system for that work: agent roles, reusable skills and a
TypeScript runner for handing a task between providers. Products live in their own repositories. Client
data, deals and documents never go in here.

## Start here

| What to inspect | Where |
|---|---|
| Executable orchestration code | [Entry point](.agents/skills/agent-handoff/src/run-task.ts), [task workflow](.agents/skills/agent-handoff/src/runner/application.ts) and [tests](.agents/skills/agent-handoff/test/runner.test.ts) |
| Architecture and permission boundaries | [How the pieces fit together](docs/engineering/ARCHITECTURE.md) |
| Current evidence and limitations | [Engineering status](docs/engineering/STATUS.md) |
| The next five engineering steps | [Roadmap](ROADMAP.md) |

Runtime code lives in [BT-agent-runtime](https://github.com/delimka/BT-agent-runtime). BT Labs uses a
commit-pinned copy; it owns the studio roles, product work and review policy. The
[repository boundary](docs/engineering/REPOSITORIES.md) explains what changes where and how to update the copy.

## How the studio works

I work through a CTO role in the main session. It coordinates specialist roles, checks their results and
brings decisions back to me. These roles are agent instructions. The full sequence below is a working
process I supervise; automatic role scheduling is planned in the roadmap.

```
Researcher ──► idea card ──► [I approve the idea]
                                   │
Product manager ──► PRD + task files ──► [I approve the scope]
                                   │
Designer / Developer ──► web UI, code, tests
                                   │
QA engineer ──► review against acceptance criteria ──► back to Developer if it fails
                                   │
Legal / Ops ──► privacy policy, cookies, deployment ──► [I approve the release]
                                   │
Marketing ──► site copy, post drafts ──► [I approve every public post]
```

The roles sit in five departments: management (CTO), product and engineering (product manager, designer,
developer, QA engineer, ops), sales and marketing (researcher, marketing, sales), documents and legal
(documents, legal) and finance. There are no department heads; the CTO hands out the work. Each role is a
short file that says what the agent owns, what it must hand back and where it has to stop and ask me. Sales,
documents and finance only ever produce drafts. I send, sign and pay.

A few rules matter more than the rest:

- **Nothing outward-facing happens without me.** Starting a product, publishing, releasing, spending
  money: the agents stop and write an approval request.
- **State lives in files, not in chat.** Every task file has a handoff section, and there is one shared
  handoff document for the whole studio. Any agent can pick up a task cold, and so can a different AI.
- **No "trust me, tests pass".** An agent can only claim a check passed if it actually ran it. QA re-runs
  everything itself.
- **No clones, no templates with a new logo.** Platforms take them down, and it's boring anyway.
- **Market claims need a source.** A model saying "great idea, 9/10" is not evidence.

## What are skills?

Roles say *who* does the work. Skills say *how* to do a specific kind of work well. A skill is a focused
instruction file an agent loads only when the task needs it, so it doesn't eat context the rest of the time.

The studio currently has skills for:

- **Testing**: what to test, how to prove a fix, how to report it honestly.
- **Security review**: secrets, auth, input handling and dependencies, checked before anything ships.
- **Design**, **accessibility**, **performance**: web UI that works with a keyboard and a screen reader and
  loads fast.
- **Debugging**, **code review and git**.
- **Agent handoff**: shared task state and a TypeScript runner. It starts Claude Code or Codex CLI, watches
  reported usage and can move a task to the other provider at a configured threshold or a terminal quota
  failure. It preserves approval stops and does not switch on an ordinary build or network failure.
  Process behavior is covered by fake-CLI tests. It has switched once on a real task: Claude hit 99% of its
  five-hour window, saved its state and stopped, and Codex picked the task up and finished it.

I didn't write all of this from scratch. A researcher agent went through popular open-source skill
collections, checked the licences, and I kept copies pinned to exact commits in
[`.agents/vendor/`](.agents/vendor/README.md). Our skills are short, opinionated and point into those copies
for the long explanations. The Android and React Native ones went out with the mobile line.
Licences are in [`.agents/THIRD_PARTY_NOTICES.md`](.agents/THIRD_PARTY_NOTICES.md).

Then there's [`.agents/BEST_PRACTICES.md`](.agents/BEST_PRACTICES.md): every time a real bug teaches
something reusable, it goes in there so the same mistake doesn't happen twice. Some of my favourites came
from the agents' own mistakes.

## What it has actually done so far

- **Task handoff.** I have continued real development with another provider after starting its session by
  hand. The task files preserved the context. That is separate from the runner's automated fallback.
- **Runner implementation.** Subscription-login checks, structured quota parsing, threshold monitoring,
  process-tree termination, atomic checkpoints and approval-status handling are implemented. The
  [status page](docs/engineering/STATUS.md) records the current validation and its limits.
- **QA feedback.** Review found a status-handling bug that could bypass an approval stop in the runner,
  and a UI freeze in an early app prototype. Both led to fixes and regression tests.

The system is used in my own projects. I have not established adoption by an external team or measured a
business time-saving claim. Nothing built this way has earned money yet.

## Use the skills in a new project

One command copies the studio's skills, vendored reference skills, best practices and role files into a project,
and sets up the agent runtime there:

```sh
python <path-to-BT-labs>/scripts/install_studio.py <project-folder>
python <path-to-BT-labs>/scripts/install_studio.py <project-folder> --update
```

Files come from a committed studio revision (`--commit`, default `HEAD`). Skills go to `.agents/skills/` (Codex)
and `.claude/skills/` (Claude Code), roles to `.claude/agents/`. The legal, finance and sales skills read laws
through `scripts/law_cache.py` and `scripts/legal-sources.json`, so both are installed too, and the first install
adds the cache folder `/knowledge/` to the project's `.gitignore`. A starter `AGENTS.md` and `CLAUDE.md` are created
only when missing and then belong to the project. `studio.lock.json` records the commit and each file's digest:
`--update` replaces unchanged files, removes dropped ones and stops on files changed in the project (`--force`
replaces them). In a Git repository with Node.js it runs the runtime's `--init` (`--no-init` skips it).
Settings (environment variables): `BT_INSTALL_GIT_TIMEOUT` (seconds per Git call, default 60) and
`BT_INSTALL_INIT_TIMEOUT` (seconds for the runtime's `--init`, default 60).
Tests: `python -m unittest scripts/tests/test_install_studio.py`.

Configuring and running agents on a task after the install: [docs/playbooks/agent-runs.md](docs/playbooks/agent-runs.md).

## Run the runner tests

Requires Node.js 22.18+ and Git; nothing to install. The tests use fake local CLIs; no model calls, accounts
or API keys are needed.

```sh
cd .agents/skills/agent-handoff
node --test "test/**/*.test.ts"
```

For real task execution, install and sign in to Claude Code and Codex CLI with subscription accounts, then
follow the [runner guide](.agents/skills/agent-handoff/references/runner.md). The root `run-task.ps1` is a
Windows convenience wrapper. It manages only the CLI processes it starts, not existing editor chats.

## Stack

- Agents: [Claude Code](https://docs.anthropic.com/en/docs/claude-code) and Codex CLI, on regular
  subscriptions.
- Products: web applications in TypeScript; the rest of the stack is picked per project.
- No paid SaaS, no paid APIs, no analytics SDKs.

## What's in this repo

| Path | What it is |
|---|---|
| [AGENTS.md](AGENTS.md) | The rules every agent follows, whether it's Claude or Codex |
| [CLAUDE.md](CLAUDE.md) | Claude Code entry point |
| [.claude/agents/](.claude/agents) | Twelve roles in five department folders, each with its model and limits |
| [.agents/skills/](.agents/skills) | The skills |
| [.agents/vendor/](.agents/vendor/README.md) | Pinned copies of the open-source skills ours build on |
| [.agents/BEST_PRACTICES.md](.agents/BEST_PRACTICES.md) | Lessons from real defects |
| [docs/process/](docs/process), [docs/templates/](docs/templates), [docs/playbooks/](docs/playbooks) | How ideas, approvals and handoffs work, plus the templates agents fill in |
| [run-task.ps1](run-task.ps1) | Starts a task with the Claude ⇄ Codex fallback |
| [ROADMAP.md](ROADMAP.md) | Planned agent-engineering work, dependencies and completion checks |
| [docs/engineering/](docs/engineering/) | Public architecture and evidence |


