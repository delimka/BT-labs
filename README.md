# BT Labs

I'm building BT Labs, a software studio where I use Claude Code and Codex to research, build and test Android
apps. I set the direction, review the results and make the release decisions. AI agents do much of the
implementation; I keep their tasks, checks and handoffs in files so the work can survive a session ending.

This repository contains the operating system for that work: agent roles, reusable skills and a Python
runner for handing a task between providers. The apps live in their own repositories.

## Start here

| What to inspect | Where |
|---|---|
| Executable orchestration code | [Entry point](.agents/skills/agent-handoff/scripts/run_task.py), [task workflow](.agents/skills/agent-handoff/scripts/agent_handoff/application.py) and [tests](.agents/skills/agent-handoff/scripts/test_run_task.py) |
| Architecture and permission boundaries | [How the pieces fit together](docs/engineering/ARCHITECTURE.md) |
| Current evidence and limitations | [Engineering status](docs/engineering/STATUS.md) |
| The next five engineering steps | [Roadmap](ROADMAP.md) |
| A real defect and recovery story | [Case study](CASE_STUDY.md) |

The runner is also maintained in [BT-agent-handoff](https://github.com/delimka/BT-agent-handoff). Its
[modular version](https://github.com/delimka/BT-agent-handoff/commit/178f590) shares the runtime and tests
with this copy: CLI, task workflow, providers, processes, quota handling and file state. The ordinary-failure
classification fix is included in both repositories.

## How the studio works

I work through a CTO role in the main session. It coordinates specialist roles, checks their results and
brings decisions back to me. These roles are agent instructions. The full sequence below is a working
process I supervise; automatic role scheduling is planned in the roadmap.

```
Researcher ──► idea card ──► [I approve the idea]
                                   │
Product manager ──► PRD + task files ──► [I approve the scope]
                                   │
Designer / Developer ──► screens, code, tests
                                   │
QA engineer ──► review against acceptance criteria ──► back to Developer if it fails
                                   │
Legal / Ops ──► privacy, Data safety, signed release ──► [I approve the release]
                                   │
Marketing ──► store listing, post drafts ──► [I approve every public post]
```

The team: CTO, researcher, product manager, designer, developer, QA engineer, legal, ops and marketing.
Each role is a short file that says what the agent owns, what it must hand back and where it has to stop
and ask me.

A few rules matter more than the rest:

- **Nothing outward-facing happens without me.** Starting a product, publishing, releasing, spending
  money: the agents stop and write an approval request.
- **State lives in files, not in chat.** Every task file has a handoff section, and there is one shared
  handoff document for the whole studio. Any agent can pick up a task cold, and so can a different AI.
- **No "trust me, tests pass".** An agent can only claim a check passed if it actually ran it. QA re-runs
  everything itself.
- **No clones, no templates-with-a-new-icon.** Store policies kill developer accounts for that, and it's
  boring anyway.
- **Market claims need a source.** A model saying "great idea, 9/10" is not evidence.

## What are skills?

Roles say *who* does the work. Skills say *how* to do a specific kind of work well. A skill is a focused
instruction file an agent loads only when the task needs it, so it doesn't eat context the rest of the time.

The studio currently has skills for:

- **Mobile**: React Native + Expo apps for Android, without the usual Windows and native-build pain.
- **Testing**: what to test, how to prove a fix, how to report it honestly.
- **Security review**: a checklist grouped by OWASP MASVS, starting from the merged Android manifest.
- **Store release**: from a working build to a Google Play submission that won't get rejected.
- **Debugging**, **performance**, **accessibility**, **code review and git**.
- **Agent handoff**: shared task state and a Python runner. It starts Claude Code or Codex CLI, watches
  reported usage and can move a task to the other provider at a configured threshold or a terminal quota
  failure. It preserves approval stops and does not switch on an ordinary build or network failure.
  Process behavior is covered by fake-CLI tests; a fully automatic switch on a real exhausted quota is
  still unverified.

I didn't write all of this from scratch. A researcher agent went through popular open-source skill
collections (Expo's own, obra/superpowers, Google's android/skills, Callstack and a few more), checked
the licences, and I kept copies pinned to exact commits in [`.agents/vendor/`](.agents/vendor/README.md).
Our skills are short, opinionated and point into those copies for the long explanations. The paid bits
(EAS cloud builds and so on) got cut. Licences are in [`.agents/THIRD_PARTY_NOTICES.md`](.agents/THIRD_PARTY_NOTICES.md).

Then there's [`.agents/BEST_PRACTICES.md`](.agents/BEST_PRACTICES.md): every time a real bug teaches
something reusable, it goes in there so the same mistake doesn't happen twice. Some of my favourites came
from the agents' own mistakes.

If you want to see how a real task went from start to finish, read the [case study](CASE_STUDY.md).

## What it has actually done so far

- **Task handoff.** I have continued real development with another provider after starting its session by
  hand. The task files preserved the context. That is separate from the runner's automated fallback.
- **Runner implementation.** Subscription-login checks, structured quota parsing, threshold monitoring,
  process-tree termination, atomic checkpoints and approval-status handling are implemented. The
  [status page](docs/engineering/STATUS.md) records the current validation and its limits.
- **QA feedback.** Review found a pending-payment UI freeze in the
  [Expo starter](https://github.com/delimka/bt-expo-starter) and a status-handling bug that could bypass an
  approval stop in the runner. Both led to fixes and regression tests; the case study explains them.
- **Android foundation.** The starter contains SQLite migrations, consent-gated ads, Play Billing and a
  local signed-build setup. Emulator checks have exercised consent and persistence. A real Play purchase
  remains unverified.

The system is used in my own projects. I have not established adoption by an external team or measured a
business time-saving claim. An original app has not shipped to Google Play yet.

## Run the runner tests

Requires Python 3.10+ and Git. The tests use fake local CLIs; no model calls, accounts or API keys are needed.

```sh
python -B -m unittest discover -s .agents/skills/agent-handoff/scripts -p "test_*.py"
```

For real task execution, install and sign in to Claude Code and Codex CLI with subscription accounts, then
follow the [runner guide](.agents/skills/agent-handoff/references/runner.md). The root `run-task.ps1` is a
Windows convenience wrapper. It manages only the CLI processes it starts, not existing editor chats.

## Stack

- Agents: [Claude Code](https://docs.anthropic.com/en/docs/claude-code) and Codex CLI, on regular
  subscriptions.
- Apps: React Native, [Expo](https://expo.dev), TypeScript, built locally on Windows.
- Money: AdMob and Google Play Billing. No paid SaaS, no analytics SDKs.

## What's in this repo

| Path | What it is |
|---|---|
| [AGENTS.md](AGENTS.md) | The rules every agent follows, whether it's Claude or Codex |
| [CLAUDE.md](CLAUDE.md) | Claude Code entry point |
| [.claude/agents/](.claude/agents) | The nine roles, each with its model and limits |
| [.agents/skills/](.agents/skills) | The skills |
| [.agents/vendor/](.agents/vendor/README.md) | Pinned copies of the open-source skills ours build on |
| [.agents/BEST_PRACTICES.md](.agents/BEST_PRACTICES.md) | Lessons from real defects |
| [docs/process/](docs/process), [docs/templates/](docs/templates), [docs/playbooks/](docs/playbooks) | How ideas, approvals and handoffs work, plus the templates agents fill in |
| [run-task.ps1](run-task.ps1) | Starts a task with the Claude ⇄ Codex fallback |
| [CASE_STUDY.md](CASE_STUDY.md) | One task, start to finish |
| [ROADMAP.md](ROADMAP.md) | Planned agent-engineering work, dependencies and completion checks |
| [docs/engineering/](docs/engineering/) | Public architecture and evidence |

Public documentation is allowlisted in Git. Company budgets, internal product plans, live task handoffs,
approval records, credentials, personal notes and raw run logs stay local. The public engineering roadmap
is separate from those internal plans.
