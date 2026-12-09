# BT Labs

AI-powered software studio. A team of AI agents researches markets, proposes product ideas, builds and tests
mobile apps, prepares releases and drafts marketing. The owner approves or rejects at defined gates.

## How it works

```
Researcher ──► idea ──► [owner approves idea]
                              │
Product Manager ──► requirements + tasks ──► [owner approves scope]
                              │
Developer ──► code + tests ──► QA Engineer ──► release checklist ──► [owner approves release]
                              │
Marketing ──► store listing + post drafts ──► [owner approves each post]
```

- Agents run on Claude Code and Codex CLI. When one reaches its usage limit, work continues on the other
  through a written handoff.
- Apps are built with React Native, [Expo](https://expo.dev) and TypeScript.
- Each app lives in its own repository. This repository holds the studio's agent rules.

## Contents

| Path | What it is |
|---|---|
| [AGENTS.md](AGENTS.md) | Rules every agent follows |
| [CLAUDE.md](CLAUDE.md) | Claude Code entry point |
| [.claude/agents/](.claude/agents) | Roles: researcher, product manager, developer, QA engineer, marketing |
| [.agents/skills/](.agents/skills) | Task-specific instructions: mobile, testing, security review, store release |
| [.agents/BEST_PRACTICES.md](.agents/BEST_PRACTICES.md) | Lessons learned from real defects |
