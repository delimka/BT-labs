# Best practices

Read before editing. Each entry is a rule learned from a real defect or owner correction. When you learn a new
reusable lesson, add it here in the same change: one short rule, the reason, and where it applies. Remove a rule
only when the code it describes no longer exists.

## Process

- Reproduce a reported bug with the owner's exact steps before changing code, and add a regression test that
  fails without the fix.
- Delete temporary verification scripts, specs and screenshot hooks before committing. Format only the files you
  changed.
- Adding a dependency must not re-resolve unrelated ones. Read the whole lockfile diff, keep only the new
  package's entries, and confirm with a frozen-lockfile install.
- A scheduled or long-running job logs "started" before it works, so a killed run is visible instead of
  silent.
- Never ask the owner to confirm something they cannot see. Show the exact artifact (build, listing text,
  post, document) before asking for approval.
- Before pushing this public repository, scan every unpushed commit (`git log -p origin/main..main`), not only the
  final files, for unreleased product names, private repositories and owner details. Skills written during
  product work named an unreleased app; the names had to be rewritten out of local history before the push.
- A scheduled or background job writes "started" to its log before it does any work, and reports a previous
  run that never finished. A job killed at start-up otherwise leaves a quiet log that looks healthy. Applies to
  the agent-handoff runner, scheduled checks and backup scripts.
- Run `pnpm audit --prod` in every product's CI, without blocking merges. Known advisories in a framework release
  otherwise surface only by chance in a local dev-server notice.
- Write handoff checkpoints before long commands. A provider quota error can prevent a final report;
  an external runner can record the stop, but cannot reconstruct work that was never written down.
- Run a frozen-lockfile install (`pnpm install --frozen-lockfile`) before a build that will be verified or
  shipped. Packages dropped from the lockfile can stay in `node_modules` and end up in the build.
- On Windows a running dev server or file watcher can lock directories in `node_modules`, so `pnpm install`
  fails with EPERM/ENOENT on a `*_tmp_*` rename. Stop your own watcher before installing; if it belongs to
  someone else, work in a `git worktree` with its own frozen install.
- Release guards that block on missing configuration compare a flag's value (`== 'true'`), never key
  presence, and cover every command that can produce a release artifact, not only the usual one. A guard that
  matched task names by pattern missed two release tasks. Never print secret values while testing a guard.
- Automation that may continue or overwrite a task checks an allowlist of resumable statuses, never a list of
  stop statuses. A denylist let a custom gate (`parked`, `needs_approval`) be overwritten and handed to another
  provider. Applies to runners, scripts and agents that change task status.
- Classify provider quota from structured events first, and match text only on the provider's final error with
  provider-specific phrasing. "rate limit exceeded" also appears in transient retry logs and third-party API
  errors. Applies to the agent-handoff runner and any provider fallback.
- Say who started a session when reporting a provider switch. A CTO report claimed "the Claude → Codex handoff
  worked for real" when the owner had started Codex by hand; only the resume from handoff files was real. Call it
  automatic fallback only when the agent-handoff runner (`claude -p`/`codex exec`) launched the next provider.
  No provider takes over on its own: an interactive session runs only when someone starts it.
- Delete `__pycache__/`/`*.pyc` recursively before archiving a Python package. Run Python tests with
  `python -B` and set `PYTHONDONTWRITEBYTECODE=1` in test subprocess environments: `-B` is not inherited by
  child Python processes. Package imports otherwise create caches that embed local paths, including the
  username. (The agent-handoff runtime is TypeScript since runtime T003 and creates no such caches.)
- Before switching branches or merging a commit that untracks files (`git rm --cached` + `.gitignore`), back up
  those files outside the repository. Git treats ignored files as expendable: checking out a branch where they
  are still tracked overwrites them, and merging the untracking commit deletes them from disk. Restore from
  history and diff afterwards. Uncommitted edits in such files are lost from Git; agent transcripts may have them.

- BT-agent-runtime is the source of runtime code; do not fix its studio snapshot independently. Adopt a
  reviewed commit with `scripts/sync_agent_runtime.py`, commit the lock and snapshot together, and record
  checks actually run. Independent copies previously diverged and left the standalone runner behind.

- A quota stop request is not evidence that a later failure was caused by quota. Preserve ordinary terminal
  errors; switch only for an explicit quota outcome, a cooperative quota checkpoint or a runner-initiated
  grace termination. Test a permission failure after the stop request, not only before it.

- Quota stop files belong to one provider attempt. Clear the previous marker before launching the next
  attempt, or use distinct paths in its prompt and watcher. A shared stale marker made a fresh provider
  stop immediately and falsely report that both subscriptions were exhausted. Applies to provider fallback.

- Check the complete CLI argument combination against the installed executable, then encode its refusal
  rules in fake CLIs. Individual help options do not prove they compose: Codex refuses `--sandbox` with
  `--approve-for-me`, which selects workspace-write itself. Applies to provider invocation changes.

- Open child-process output files in write mode, not append mode, on Windows. Git hooks run by MSYS `sh`
  wrote nothing to an append-only handle, so a failing hook's message vanished from the runner's log. Applies to
  any runner that captures child output to a file.

- Pass values through Windows PowerShell npm shims without double quotes, and never as a bare `-`. PowerShell
  5.1 strips embedded double quotes (`key="v"` arrives as `key=v`) and `-File` refuses a lone `-` argument.
  Use TOML literal strings (`'...'`) for Codex `-c` values. Applies to provider invocation on Windows.

- Test a CLI launch path through the runner's real spawn options, not a separate `spawnSync`. Windows
  PowerShell 5.1 started with `detached: true` (no console) exits 0 without running its script, so the npm
  shim test passed while the runner could never start Codex through the shim. Applies to process launching.

- Before running a tool outside the sandbox, check every input it will read or fetch, not only the setting
  that enables it. A base-ref allow list for install scripts still let pnpm run agent-written root scripts and
  fetch tarball URLs planted in the manifest and lockfile. Applies to any tool that runs agent-written input
  with more rights than the agent has.

- Quote laws and other official texts from the local cache (`scripts/law_cache.py --section`), never from a
  summarising web-fetch tool. That tool paraphrased provisions, cut a 4 MB act at about 330k characters and
  returned a Lithuanian text for an English URL, so the legal role read and cited text that was not there.

- A download is complete only when its byte count matches `Content-Length`; catch the HTTP library's incomplete
  read error too. `urllib` returned 18 of 1000 bytes with status 200, so a cut legal text would have been stored as
  the official version. Applies to every script that stores fetched files.

- Set timestamps that the database compares (`finished_at >= started_at`) with the database clock (`now()`), not
  the host's `new Date()`. The host clock ran behind the Docker database's, so a check constraint rejected a run
  finished on the host. Applies to every table with time-order checks.

- Set environment variables in pnpm scripts as `NAME=value cmd` only with `shellEmulator: true` in
  `pnpm-workspace.yaml`; Windows cmd otherwise fails the script. Tools that read an opt-out once at start-up
  (Next.js telemetry) must get it from the script, not from their config file. Applies to every web product.
- Edit a Markdown section by its heading at the start of a line (`^## Handoff$`), never by the first substring
  match: a criterion that quotes `## Handoff` made a script cut six acceptance criteria from a task file.
  After a scripted edit, check that the other sections are intact.
- No hard-coded values (owner rule): thresholds, limits, timeouts, intervals, sizes, ports, URLs, paths and
  provider names come from one documented configuration (settings file or environment with defaults in one
  module); apps with a UI show and change them in a settings page. Move a literal into it when you touch it.
- A feature that reads files another tool writes is done only after one check on the real layout, not only on
  fixtures: backlog 011 passed tests and QA but found no runs, because imported projects pointed at the product
  folder while the runtime writes runs in the studio root.
- Tests that start the app take only the database variables from the developer's `.env`; every other setting
  comes from its default or the test. Otherwise a value in `.env` (an agent profile) changes what the tests run.
- A Next.js server component must not call functions exported from a `'use client'` module: they become client
  references and the page fails at render. Keep shared formatting helpers in a plain module (backlog 012).
- Run a manual check of an unmerged migration on a restored scratch copy of the owner database (backup,
  restore under another name, migrate), never on the owner database itself; remove the copy afterwards
  (backlog 013).
- In a component test, wait until a button is enabled before clicking it: a click during a pending transition
  does nothing and the test fails only sometimes (backlog 013, 2 of 7 runs). Run a new UI test file ten times.
- A client that may call only loopback addresses must not follow redirects: check a 3xx answer explicitly
  (`redirect: 'manual'`) and refuse it with its own message, so a local server cannot forward the call to
  another host (backlog 013).
- Never name a form control after a form property or method (`reset`, `submit`, `action`, `method`): the
  control shadows it, so React's form reset broke and the settings page stopped updating after a second save
  (backlog 012, found in 015).
- A database container that `docker compose up --wait` reports healthy can still time out connections when every
  test file creates its database at once. Test helpers wait until `SELECT 1` answers (retrying refused and timed-out
  connections up to a set total, failing at once on a wrong password) and take test timeouts from one test settings
  module, not from the app's own timeout. When a plain cold start does not reproduce such a failure, slow the
  database down (`docker update --cpus 0.3` on a separate compose project) instead of declaring it fixed (backlog 016).
- To ask before browser Back drops unsaved text, cancel the Navigation API's `navigate` event (`traverse`,
  `cancelable`), not `popstate`: `popstate` arrives after the history moved and the router has rendered, and undoing
  it changes the history. Keep `beforeunload` for close, reload and Back to another document, which cannot be
  cancelled (backlog 016).

## UI

- Give each repeated control a unique accessible name that starts with its visible text ("Yes, payroll
  payments in November 2026"). In an earlier app the group label of a radio group was not announced, so a
  screen reader read "Yes"/"No" twice with no context; a group label cannot be relied on to carry it.
- Stopping the shell of a background dev server on Windows can leave its `node` process listening. Note the
  PID when you start the server and stop that process yourself; do not assume the task stop ended it.

## Payments and releases

- Every payment outcome (paid, pending, unknown state, error) must clear the UI busy state, and a later
  confirmation of a pending payment must still unlock. An earlier starter left "Get Pro" spinning for the whole
  session on a pending payment. Keep payment logic in a framework-free controller and test each outcome
  against a mocked provider.
- A cached entitlement must never overwrite a fresher answer from the payment provider. Ignore the cache once
  the provider has replied.
- Templates fail release builds while sample values remain (sample IDs, empty privacy policy URL); development
  builds may keep them. A forgotten sample value ships silently otherwise.
