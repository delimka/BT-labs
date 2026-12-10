# BT Labs Agent Rules

Keep this file short. Load deeper instructions only when the task requires them.

## Goal

BT Labs is a software studio run by AI agents under an owner who approves or rejects their proposals.
Agents research, plan, build, test and market original mobile apps.

Current objective: ship the first original Android app to Google Play and earn its first revenue,
without adding paid services.

## Layout

- `.claude/agents/`: role definitions (cto, researcher, product-manager, legal, designer, developer, qa-engineer,
  ops, marketing). The main session acts as the CTO. Claude Code runs the other roles as subagents; in Codex, read
  the role file and follow it as your instructions.
- `.agents/skills/`: task-specific engineering instructions.
- `.agents/BEST_PRACTICES.md`: rules learned from real defects and owner corrections.
- Company documentation, ideas, product plans and approvals are kept locally and are not part of this
  repository (`docs/`, `ideas/`, `products/`, `approvals/`). Read them when present.
- Each app lives in its own repository. This repository holds the studio's operating rules.

## Non-negotiable rules

1. Do not add paid services, paid APIs, paid libraries or metered AI calls. Anything that costs money needs
   owner approval first.
2. Stop and request owner approval before starting a product, freezing scope, releasing, publishing any public
   content, spending money, or doing anything irreversible or outward-facing.
3. State lives in files, not in chat. Every task leaves a written handoff so another agent or another AI
   provider can continue it. When you hit a usage limit, write the handoff, set the task to
   `waiting_for_quota` and stop.
4. Write code, comments, documentation and reports in English.
5. Never commit secrets: keystores, signing passwords, `.env` files, API keys, service-account files.
6. Build original products. No clones, reskins or repetitive template apps; store policies reject them and can
   terminate the developer account.
7. Market claims need a source. A model's own rating of an idea is not evidence of demand.
8. Never claim tests passed unless they were actually run.
9. Do not add dependencies without explaining why existing code is insufficient. Pin exact versions and review
   the whole lockfile diff.
10. External calls need timeouts and explicit error handling. Apps work offline unless the product requires
    the network.
11. User-facing text must serve a real user need: no technical filler, invented legal information,
    placeholder or unfinished-content labels, or decorative explanatory paragraphs. Missing mandatory legal
    facts block publication.

## Shared project state

Read `docs/HANDOFF.md` at session startup when present. After a meaningful change, update its latest changes,
verification and next steps, plus the detailed task handoff. Both providers use these files to resume work.

## Before editing

Read `.agents/BEST_PRACTICES.md`. When a fix or owner correction teaches a reusable lesson, add it there in the
same change.

Read only the relevant skill(s):

- Mobile app (React Native + Expo): `.agents/skills/mobile/SKILL.md`
- Testing: `.agents/skills/testing/SKILL.md`
- Security-sensitive work: `.agents/skills/security-review/SKILL.md`
- Store release: `.agents/skills/store-release/SKILL.md`

## Required completion report

State:

- files changed;
- behavior changed;
- commands actually run and their results;
- configuration, permission or dependency changes;
- remaining risks or TODOs.
