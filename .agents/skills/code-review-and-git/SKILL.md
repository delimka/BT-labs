---
name: code-review-and-git
description: Use when committing, branching, using worktrees, requesting or performing a code review, responding to review feedback, or finishing a branch (merge, pull request, keep or discard). Covers the approval gates for push, merge to main and publishing.
---

# Code review and Git

## Approval gates (override everything below)

- Pushing to a remote, merging into `main`, opening a public pull request, tagging a release and publishing
  anything need Founder approval, requested through the CTO. Prepare the change, report it, and wait.
- Never force-push, rewrite published history, delete a remote branch or discard work without an explicit
  Founder instruction for that exact action.
- Do not skip hooks (`--no-verify`) or signing. If a hook fails, fix the cause.
- Never commit secrets: keystores, signing passwords, `.env` files, API keys, service-account files. Check
  `git status` and the staged diff before every commit.

## Branches and commits

- Work in the product repository on `task/NNN-short-name`, branched from an up-to-date `main`. Never commit
  directly on `main`.
- Commit messages: imperative English summary of 72 characters or fewer ("Add export to CSV", not "Added" or
  "Adds"), then a short body on why when it is not obvious. No AI or tool attribution trailers
  (`Co-Authored-By` an assistant, "Generated with ...") unless the repository's own rules ask for them.
- One logical change per commit. Format only the files you changed. Delete temporary scripts, screenshots and
  debug logging before committing.
- Stage specific files (`git add <path>`), not `git add -A`, and read `git diff --staged` before committing.
- Dependency changes: commit `pnpm-lock.yaml` with the change; the lockfile diff touches only the new or
  upgraded package.

## Untracking files: back up first

Before switching branches or merging a commit that untracks files (`git rm --cached` plus a `.gitignore`
entry), copy those files outside the repository. Git treats ignored files as expendable: checking out a branch
where they are still tracked overwrites them, and merging the untracking commit deletes them from disk.
Afterwards restore from the backup or from history and diff. Uncommitted edits in such files exist nowhere in
Git.

## Worktrees (optional isolation)

Use a worktree when work must not disturb the current checkout (parallel agents, a long task next to a
review).

1. Check whether you are already in one: compare `git rev-parse --git-dir` with
   `git rev-parse --git-common-dir`; if they differ (and it is not a submodule), do not create another.
2. Prefer the agent tool's native worktree feature. Otherwise use `git worktree add .worktrees/<branch> -b
   <branch>`, after confirming `.worktrees/` is ignored (`git check-ignore -q .worktrees`).
3. Install dependencies (`pnpm install --frozen-lockfile`) and run the test suite to confirm a green baseline
   before changing anything. Report baseline failures instead of working on top of them.
4. Remove only worktrees you created, from outside them. If removal is refused because of uncommitted or
   untracked files, show the files and ask; never `--force`.

Windows: keep worktree paths short (native builds hit the 260-character path limit).

Detail: `.agents/vendor/superpowers/skills/using-git-worktrees/SKILL.md`.

## Requesting a review

Every task goes to QA (status `review`) with its handoff. For larger changes, also request a focused review
before handing over.

1. Record the range: `BASE=$(git merge-base main HEAD)` and `HEAD=$(git rev-parse HEAD)`.
2. Give the reviewer written context, not your session history: what was built, the task file and acceptance
   criteria, the base and head SHAs, how to verify, and known gaps.
3. The reviewer works read-only (`git diff`, `git show`, `git log`); to run another revision it uses a
   separate worktree and never moves the reviewed checkout.
4. The reviewer reports strengths and issues sorted as Critical (bugs, security, data loss, broken
   behavior), Important (design problems, missing requirements, poor error handling, test gaps) and Minor
   (style, small clean-ups), each with file and line, and lists anything it set aside as out of scope.

Reviewer prompt template: `.agents/vendor/superpowers/skills/requesting-code-review/code-reviewer.md`.

## Performing a review

- Check the diff against the acceptance criteria line by line, then correctness, error handling, tests that
  would catch a regression, security (see the `security-review` skill), accessibility for UI changes, and
  BT Labs rules (pinned versions, no paid services, offline first, no secrets).
- Check structure: each new function and type sits with its owning feature, does not repeat an existing one
  (search `src/` for the same name and behaviour), and screens hold no logic that could live in a React-free
  module. See "One owner for every piece of code" in the `mobile` skill.
- Run the tests yourself; do not rely on the author's report.
- Calibrate severity honestly; not everything is Critical. A finding needs a file, a line and a concrete
  failure scenario.

## Receiving review feedback

1. Read all feedback before changing anything. If any item is unclear, ask about it first: items are often
   related.
2. Check each item against the code. Is it correct for this codebase, this React Native and Expo version, and
   the Founder's earlier decisions?
3. If it is wrong, push back with evidence (code, a test, documentation). If it conflicts with a Founder or
   CTO decision, escalate instead of choosing.
4. If it suggests building something unused ("implement this properly"), search for real usage first; do not
   add unneeded features.
5. Fix in order: blocking (bugs, security), then simple, then complex. One item at a time, with tests, and
   run the suite after each.
6. Reply with what changed and where. Skip performative agreement and thanks; the fix is the answer. If your
   pushback was wrong, say so in one line and fix it.

Severity handling: fix Critical now, fix Important before the task moves on, log Minor items in the task
handoff.

Detail: `.agents/vendor/superpowers/skills/receiving-code-review/SKILL.md`.

## Finishing a branch

1. Run the full test suite, type check and lint on the tree you are about to integrate. If anything fails,
   stop and report.
2. Confirm the base branch (usually `main`) from the task.
3. Update the task handoff and set status `review`. Then present the options to the CTO, who asks the Founder
   where approval is needed:
   - merge into `main` locally (approval needed);
   - push the branch and open a pull request (approval needed);
   - keep the branch as it is.
4. After an approved merge, rerun the tests on the merged result before deleting the branch
   (`git branch -d`). If they fail, keep the branch and investigate.
5. Discard work only on an explicit Founder instruction, after listing exactly what would be lost (branch,
   commits, worktree, uncommitted files).

A rejected push means the remote moved: fetch and investigate. Never force-push to resolve it.

Detail: `.agents/vendor/superpowers/skills/finishing-a-development-branch/SKILL.md`.

Sources: [obra/superpowers](https://github.com/obra/superpowers) requesting-code-review,
receiving-code-review, finishing-a-development-branch, using-git-worktrees (MIT, adapted: push, merge and
publishing gated by Founder approval); BT Labs `AGENTS.md` and `.agents/BEST_PRACTICES.md`.
