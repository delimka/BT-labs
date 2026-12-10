# BT Labs

BT Labs is a small software studio where the "employees" are AI agents and I'm the owner CEO and founder.

This repo is the front page of the studio. The apps themselves live in their own repositories.

## How the studio works

I talk to one agent, the CTO. The CTO picks the next task, hands it to the right specialist, checks what
comes back and asks me when a decision is mine to make.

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
- **Agent handoff**: a shared state document plus a small runner. When Claude Code hits its usage limit
  in the middle of a task, the runner hands the same task to Codex CLI (or the other way round), using the
  subscriptions I already have, no paid API keys. It's also its own repo:
  [agent-handoff](https://github.com/delimka/BT-agent-handoff).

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

Honest status, no marketing:

- **Idea research.** The researcher went through ten app ideas, checked the competition on Google Play and
  scored each one. None scored high enough, so nothing went to me for approval. Turns out "no app does
  this" is almost never true. That's the system working as intended.
- **[Expo starter app](https://github.com/delimka/bt-expo-starter).** A reusable template every future app starts from: SQLite with migrations, AdMob
  that only loads after the user gives consent (Google UMP), a "Pro" one-time purchase that removes ads,
  and a signed release build on Windows. It's checked on an emulator: consent form, test ad, data
  surviving a restart. A real purchase isn't verified yet because that needs a Play Console product.
- **QA earned its keep.** It sent the starter back because a pending payment could freeze the Pro buttons,
  and the handoff runner back because a fallback could skip one of my approval gates. Both are fixed now
  and covered by regression tests.
- **Claude ⇄ Codex handoff.** The runner and its tests are done. A real switch between the two accounts
  hasn't been tested yet.

First app in the store: not yet. That's the next milestone.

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

Not here: budget, roadmap, decision log, idea cards, product task files and my approvals. Those stay on my
machine.
