---
name: debugging
description: Use when a bug, crash, failing or flaky test, build or deployment failure, or any unexpected behavior appears, before proposing or making a fix. Covers root-cause investigation, escalation after repeated failed fixes, and browser, server and Windows diagnostics for web applications.
---

# Debugging

Find the root cause before changing code. A fix for a symptom you do not understand usually moves the bug.

## The four phases

Finish each phase before starting the next.

### 1. Investigate the root cause

1. Read the whole error: message, stack trace, file paths, line numbers, error codes, and the first error in
   a long build log (later errors are often consequences).
2. Reproduce it reliably with exact steps. For a reported bug, use the reporter's steps on the same kind of
   build (development or production), browser and data. If you cannot reproduce it, gather more data; do not guess.
3. Check what changed: `git diff`, `git log`, lockfile diff, new dependencies, config, SDK or tool versions,
   environment variables, deployment configuration.
4. In a chain of components (browser, API route, server logic, database, third-party API), log what enters and leaves each boundary
   once, to find the layer where it breaks. Then investigate only that layer.
5. Trace a bad value back to where it was created and fix it there, not where it crashed.
   Technique: `.agents/vendor/superpowers/skills/systematic-debugging/root-cause-tracing.md`.

### 2. Compare with a working pattern

- Find similar code or configuration that works (in this repository, another studio product, or the
  library's example) and list every difference, however small.
- Read the reference implementation or documentation for the installed version completely before applying
  it.

### 3. Test one hypothesis at a time

- Write it down: "X is the root cause because Y."
- Make the smallest change that tests it. One variable at a time.
- If it did not work, form a new hypothesis. Do not stack another fix on top; revert the failed attempt.
- If you do not understand something, say so and research it instead of pretending.

### 4. Fix with a failing test first

1. Write a test that reproduces the bug and watch it fail (see the `testing` skill).
2. Make one fix for the root cause. No unrelated clean-ups in the same change.
3. Run the test and the full suite. Prove the regression test: fails with the fix reverted, passes with it.
4. Remove temporary logging, scripts and screenshot hooks before committing.

## Stop after three failed fixes

Count your fix attempts. After three that did not work, stop. Repeated failures, especially when each fix
reveals a new problem somewhere else, point to a wrong design or a wrong assumption, not to a missing fourth
tweak.

- Write in the task handoff: the symptom, how to reproduce it, each hypothesis and fix tried, and the
  evidence.
- Set the task to `blocked` and escalate to the CTO (and through the CTO to the Founder if it changes scope,
  architecture or cost). Do not try fix number four without that discussion.

If the investigation shows the cause is truly external (browser, network, hosting, third-party service), document what you
checked, add handling (timeout, clear error message, retry where safe) and logging that would show it next
time. "No root cause found" usually means the investigation is incomplete.

## Red flags: return to phase 1

- "Quick fix now, investigate later."
- "Let me just try changing X."
- Several changes at once before running anything.
- Proposing fixes before reading the full error or reproducing it.
- Skipping the test because you will "check it manually".
- One more attempt after two or more failures.

## Web application tools

### Logs and inspection

- Browser: DevTools Console for client errors, Network for each request's status, payload, response and
  timing, Application for cookies and storage. Reproduce with the cache disabled and in a private window to
  rule out stale state and extensions.
- Server: read the development server's terminal or the hosting's logs for the same request; correlate by
  time and route. Log what enters and leaves the failing handler once, then remove the logging.
- Production builds minify code; map stack traces with the build's source maps instead of guessing from
  minified names. Keep source maps out of public deployment unless the product decides otherwise.
- "Works locally, fails deployed": compare environment variables (names, not values), runtime version,
  build command, base URL and paths, and case-sensitive file names (Windows is case-insensitive, most Linux
  hosts are not).

### Dependency and build failures

Check these before reading framework internals:

1. A frozen-lockfile install ran after the last lockfile change; packages dropped from the lockfile can stay
   in `node_modules`.
2. The runtime version matches what the repository declares (`engines`, `.nvmrc` or equivalent).
3. Clear the framework's build cache directory and rebuild when a change does not show up or modules resolve
   strangely.
4. Rerun the failing command with its verbose or debug flag and read the first error.

Windows-specific:

- EPERM/ENOENT during install: a running dev server or watcher holds files in `node_modules`. Stop your own
  process (by the PID you noted when starting it) and reinstall.
- Paths that look truncated or files that cannot be created: the 260-character `MAX_PATH` limit. Keep the
  repository in a short path and enable Windows long paths.

### Flaky tests

Fixed sleeps and races cause most flakiness. Wait for the real condition (`findBy*`, `waitFor`, fake timers,
the browser runner's waits). Technique:
`.agents/vendor/superpowers/skills/systematic-debugging/condition-based-waiting.md`.

## Record the lesson

When a bug teaches a rule that would prevent a whole class of defects, add one short entry to
`.agents/BEST_PRACTICES.md` in the same change: the rule, the reason, and where it applies.

Full process and supporting techniques: `.agents/vendor/superpowers/skills/systematic-debugging/SKILL.md`
(also `defense-in-depth.md`).

Sources: [obra/superpowers](https://github.com/obra/superpowers) systematic-debugging (MIT, adapted); web and
Windows specifics written by BT Labs from `.agents/BEST_PRACTICES.md`.
