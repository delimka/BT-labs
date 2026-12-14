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
- Expo apps on Windows use pnpm `nodeLinker: hoisted` and `autoInstallPeers: false` in `pnpm-workspace.yaml`.
  The isolated layout pushed native paths past 260 characters and ninja failed ("build.ninja still dirty after
  100 tries"); auto-installed optional peers (reanimated, worklets) were autolinked at versions the SDK does not
  expect. Applies to every app repository.
- Never ask the owner to confirm something they cannot see. Show the exact artifact (build, listing text,
  post, document) before asking for approval.
- Hoisted pnpm paths can still exceed Windows MAX_PATH in generated C++ objects. Use Android SDK CMake
  3.31.6 (Ninja 1.12.1) through local `android.cmakeVersion=3.31.6`, with Windows long paths enabled;
  CMake 3.22.1 bundles Ninja 1.10.2. Applies to local Expo Android builds.
- Before pushing this public repository, scan every unpushed commit (`git log -p origin/main..main`), not only the
  final files, for unreleased product names, private repositories and owner details. Skills written during
  product work named an unreleased app; the names had to be rewritten out of local history before the push.
- A scheduled or background job writes "started" to its log before it does any work, and reports a previous
  run that never finished. A job killed at start-up otherwise leaves a quiet log that looks healthy. Applies to
  the agent-handoff runner, scheduled checks and backup scripts.
- Run `pnpm audit --prod` in every app's CI, without blocking merges. Known advisories in a framework release
  otherwise surface only by chance in a local dev-server notice.
- Write handoff checkpoints before long commands. A provider quota error can prevent a final report;
  an external runner can record the stop, but cannot reconstruct work that was never written down.
- Run `pnpm install --frozen-lockfile` before a native build that will be verified or shipped. With the hoisted
  layout, packages dropped from the lockfile stay in `node_modules` (52 did in the Expo starter) and can be
  autolinked. If a build already ran, check its autolinking output (`android/build/generated/autolinking/`,
  `ExpoModulesPackageList.kt`).
- On Windows a running Metro watches `node_modules` and can lock directories, so `pnpm install` fails with
  EPERM/ENOENT on a `*_tmp_*` rename. Stop your own Metro before installing; if it belongs to someone else, work
  in a `git worktree` with its own frozen install. A debug build on the emulator loads JS from `10.0.2.2:8081`
  by default, so `adb reverse` alone does not redirect it to another port: set the app's development server
  host (dev menu, or `debug_http_host`) and remove it afterwards.
- When an Android emulator cannot reach Metro at `10.0.2.2`, run `adb reverse tcp:8081 tcp:8081` and set the
  development server to `localhost:8081`. Do not change app code or firewall rules for it.
- Test Gradle guards that run in `gradle.taskGraph.whenReady` (such as missing release signing) with
  `gradlew --dry-run <task>`: it fails in seconds without compiling. To simulate a missing property, prefer an
  empty command-line value (`-PBT_UPLOAD_STORE_PASSWORD=`), which overrides `gradle.properties` without touching
  it. If a settings file must be hidden, rename it and restore it in a `finally` block, then compare its hash.
  Never print signing values.
- Gradle release guards hook the `package<Variant>`/`package<Variant>Bundle` tasks of release variants
  (`androidComponents.onVariants`), not a task-name regex: a regex missed `signReleaseBundle` and
  `packageReleaseUniversalApk`. Dry-run every release task from `:app:tasks --all`. Override flags compare the
  value (`== 'true'`), never key presence. Config plugins replace their generated block between start and end
  markers on every prebuild; skipping when the marker exists left stale values after a non-clean prebuild.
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
  wrote nothing to an append-only handle, so a failing hook's message vanished from the broker log. Applies to
  any runner that captures child output to a file.

- Pass values through Windows PowerShell npm shims without double quotes, and never as a bare `-`. PowerShell
  5.1 strips embedded double quotes (`key="v"` arrives as `key=v`) and `-File` refuses a lone `-` argument.
  Use TOML literal strings (`'...'`) for Codex `-c` values. Applies to provider invocation on Windows.

- Test a CLI launch path through the runner's real spawn options, not a separate `spawnSync`. Windows
  PowerShell 5.1 started with `detached: true` (no console) exits 0 without running its script, so the npm
  shim test passed while the runner could never start Codex through the shim. Applies to process launching.

- Before running a tool outside the sandbox, check every input it will read or fetch, not only the setting
  that enables it. A base-ref allow list for install scripts still let pnpm run agent-written root scripts and
  fetch tarball URLs planted in the manifest and lockfile. Applies to capability brokers and owner-side tools.

## Mobile UI

- Give each control a unique accessible name that starts with its visible text ("Yes, payroll payments in
  November 2026"). An `aria-label` on a React Native `role="radiogroup"` View was not exposed on Android
  (uiautomator showed only "Yes"/"No" twice), so a group label cannot carry the context.
- Stopping the shell of a background `expo start` on Windows leaves its `node` Metro listening. Note the PID
  when you start Metro and stop that process yourself; do not assume the task stop ended it.

## Mobile billing and releases

- Every purchase outcome (purchased, pending, unknown state, error) must clear the UI busy state. Pending is a
  normal Play outcome, and a later `purchased` event must still unlock. The Expo starter left "Get Pro" spinning
  for the whole session on a pending payment. Keep purchase logic in a React-free controller and test each
  outcome against a mocked store.
- Give store calls app-level timeouts. Time the purchase sheet only while the app is in the foreground: the Play
  sheet moves the app to background, and a fixed timeout would cut off a user who is paying.
- A cached entitlement must never overwrite a fresher store answer. Ignore the cache once the store has replied.
- Templates fail release builds while sample values remain (Google sample AdMob IDs, empty privacy policy URL).
  Debug builds keep them. A forgotten sample ID serves only test ads, so it earns nothing, and Google Play
  requires a privacy policy for apps with ads.
