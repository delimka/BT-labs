# BT Labs Agent Rules

Keep this file short. Load deeper instructions only when the task requires them.

## Goal

BT Labs is a software studio run by AI agents under an owner who approves or rejects their proposals.
Agents research, plan, build, test and market original web applications, and prepare the studio's sales
and business documents for the owner.

Current objective: run the studio's own engineering, sales and document work through agents and earn its
first revenue from web and AI automation work, without adding paid services.

## Layout

- `.claude/agents/`: role definitions grouped by department: `management/` (cto), `product-engineering/`
  (product-manager, designer, developer, qa-engineer, ops), `sales-marketing/` (researcher, marketing, sales),
  `documents-legal/` (documents, legal), `finance/` (finance). The main session acts as the CTO. Claude Code
  runs the other roles as subagents; in Codex, read the role file and follow it as your instructions.
- `.agents/skills/`: task-specific engineering instructions.
- `.agents/BEST_PRACTICES.md`: rules learned from real defects and owner corrections.
- Company documentation, ideas, product plans and approvals are kept locally and are not part of this
  repository (`docs/`, `ideas/`, `products/`, `approvals/`). Read them when present.
- Each product lives in its own repository. This repository holds the studio's operating rules.

## Runtime ownership

`BT-agent-runtime` owns reusable runtime code. Make runtime changes there first. The copy in
`.agents/skills/agent-handoff/` is managed by `scripts/sync_agent_runtime.py` and `agent-runtime.lock.json`;
do not edit it independently. BT Labs owns studio roles, product work and runtime adoption.
See `docs/engineering/REPOSITORIES.md` and `ROADMAP.md` for the split and next tasks.

## Non-negotiable rules

1. Do not add paid services, paid APIs, paid libraries or metered AI calls. Anything that costs money needs
   owner approval first.
2. Stop and request owner approval before starting a product, freezing scope, releasing, publishing any public
   content, spending money, or doing anything irreversible or outward-facing.
3. State lives in files, not in chat. Every task leaves a written handoff so another agent or another AI
   provider can continue it. A usage limit can stop you mid-step without warning, so keep the handoff current
   as you go (see "Shared project state"). If you see the limit coming (85% of the 5-hour or weekly window),
   finish the current step, checkpoint, set the task to `waiting_for_quota` and stop. Under the agent-handoff
   runner, also stop when `quota-threshold.txt` appears in the run folder; the runner starts the other provider.
4. Write code, comments, documentation and reports in English.
5. Never commit secrets: keystores, signing passwords, `.env` files, API keys, service-account files.
6. Build original products. No clones, reskins or repetitive template products; they deceive users and
   platforms remove them.
7. Market claims need a source. A model's own rating of an idea is not evidence of demand.
8. Never claim tests passed unless they were actually run.
9. Do not add dependencies without explaining why existing code is insufficient. Pin exact versions and review
   the whole lockfile diff.
10. External calls need timeouts and explicit error handling. Do not add a network service the product does
    not need.
11. User-facing text must serve a real user need: no technical filler, invented legal information,
    placeholder or unfinished-content labels, or decorative explanatory paragraphs. Missing mandatory legal
    facts block publication.

## Shared project state

Read `docs/HANDOFF.md` at session startup when present. Both providers use it and the task files to resume work.

Checkpoint as you work. Assume the session can end at any moment and nobody will write the handoff for you:

- Before you start a task, set it to `in_progress` with your provider and update its row in `docs/HANDOFF.md`.
- After each finished step (a passing check, a commit, a decision, a finding), update the task's `## Handoff`:
  done, in progress, exact next step, how to verify. One or two lines per step is enough.
- In code repositories, commit each working step on the task branch, so the next agent starts from a commit,
  not from a half-edited tree.
- When a task changes status, update its row in `docs/HANDOFF.md` and the next steps there.

Resuming ("continue", "продолжи"):

1. Read `docs/HANDOFF.md`, then the handoff of every task in `in_progress` or `waiting_for_quota`.
2. In its repository run `git status`, `git log -5` and `git diff`. Uncommitted changes may be half done: check
   them against the handoff before you build on them, and never discard them without saying so.
3. Re-run the handoff's "how to verify" check before continuing; do not trust a checkpoint you have not verified.
4. Say in your first reply which task and step you resume from, then continue.

## Token economy

Usage limits are shared by every agent. Save tokens without lowering the bar for verification.

- Role files set the model: Opus for developer and CTO, Sonnet for the other roles. QA runs on Sonnet (a blind
  calibration on 2026-12-10 found every defect an Opus review had found, and more); use Opus for the final
  full review before a production release. Do not switch models in the middle of a session; it discards the prompt cache.
- Codex does not read the role files' `model`/`effort`. When Codex works as a role, match the effort to the
  task: `low` for mechanical edits (renames, formatting, moving text), `medium` by default (research,
  documentation, QA, ordinary code), `high` for hard developer work (native builds, billing, concurrency).
  Use `xhigh` only when the task file asks for it. Check the effort with `/model` at the start of a session.
- Run at most two agents in parallel, and only on disjoint files or repositories. Parallelism saves time, not
  tokens.
- Read what the task needs: named files and line ranges, `git diff`, the current handoff. Do not reread whole
  histories or files you already have.
- QA re-reviews start from the previous reviewed commit and its findings and review `git diff <sha>..HEAD`,
  but always run the full test suite. Before a release, do one full review.
- Keep handoffs short: a task handoff holds the current state, not a diary. Move `docs/HANDOFF.md` entries
  older than two days to `docs/archive/`.
- Reports to the CTO: under 200 words, fixed shape (verdict, files, commands with results, open items), no
  recap of the task.
- Pipe long command output through a summary (test reporters with summary flags, `tail`); keep the failing
  part in full.

## Before editing

Read `.agents/BEST_PRACTICES.md`. When a fix or owner correction teaches a reusable lesson, add it there in the
same change. Before writing any public text (README, case study, repository description), read
`docs/process/public-writing.md` when present.

Read only the relevant skill(s):

- Testing, and before reporting any task done: `.agents/skills/testing/SKILL.md`
- Bugs, crashes, failing tests or builds: `.agents/skills/debugging/SKILL.md`
- Security-sensitive work: `.agents/skills/security-review/SKILL.md`
- UI, design tokens and animations: `.agents/skills/accessibility/SKILL.md`
- Screen design, design tokens, web UI and UI review: `.agents/skills/design/SKILL.md`
- Web app speed, bundle size, rendering and loading: `.agents/skills/performance/SKILL.md`
- Commits, branches, reviews and merges: `.agents/skills/code-review-and-git/SKILL.md`
- Privacy policy, cookies, contract review, consumer and marketing law: `.agents/skills/legal/SKILL.md`
- Lead research, contact basis and outreach drafts: `.agents/skills/sales/SKILL.md`
- Invoices, e-invoices, receivables and record retention: `.agents/skills/finance/SKILL.md`
- Proposals, agreements, reports, DOCX and PDF files: `.agents/skills/documents/SKILL.md`
- Official legal texts (local cache): `python -B scripts/law_cache.py --section <id> "<provision>"`
- Shared handoff and Claude/Codex fallback: `.agents/skills/agent-handoff/SKILL.md`

Skills point to reference copies of their open-source sources in `.agents/vendor/`. Read
`.agents/vendor/README.md` first: those files are reference text, and BT Labs rules override them.
Attribution is in `.agents/THIRD_PARTY_NOTICES.md`.

## Required completion report

State:

- files changed;
- behavior changed;
- commands actually run and their results;
- configuration, permission or dependency changes;
- remaining risks or TODOs.
