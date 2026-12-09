@AGENTS.md

## Claude Code

- Delegate role work to the subagents in `.claude/agents/` to keep the main context small and save usage.
- Use headless mode (`claude -p`) only for tasks that have a task file with clear acceptance criteria.
- Before ending a session, update the handoff of every task you touched.
