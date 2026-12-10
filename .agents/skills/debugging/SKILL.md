---
name: debugging
description: Use when a bug, crash, failing or flaky test, build failure (Gradle, CMake, Metro), or any unexpected behavior appears, before proposing or making a fix. Covers root-cause investigation, escalation after repeated failed fixes, and React Native, Android and Windows build diagnostics.
---

# Debugging

Find the root cause before changing code. A fix for a symptom you do not understand usually moves the bug.

## The four phases

Finish each phase before starting the next.

### 1. Investigate the root cause

1. Read the whole error: message, stack trace, file paths, line numbers, error codes, and the first error in
   a long build log (later errors are often consequences).
2. Reproduce it reliably with exact steps. For a reported bug, use the reporter's steps on the same kind of
   build (debug or release) and device. If you cannot reproduce it, gather more data; do not guess.
3. Check what changed: `git diff`, `git log`, lockfile diff, new dependencies, config, SDK or tool versions,
   environment variables.
4. In a chain of components (JS, native module, Gradle, device), log what enters and leaves each boundary
   once, to find the layer where it breaks. Then investigate only that layer.
5. Trace a bad value back to where it was created and fix it there, not where it crashed.
   Technique: `.agents/vendor/superpowers/skills/systematic-debugging/root-cause-tracing.md`.

### 2. Compare with a working pattern

- Find similar code or configuration that works (in this repository, the BT Labs starter, or the library's
  example app) and list every difference, however small.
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

If the investigation shows the cause is truly external (device, network, store service), document what you
checked, add handling (timeout, clear error message, retry where safe) and logging that would show it next
time. "No root cause found" usually means the investigation is incomplete.

## Red flags: return to phase 1

- "Quick fix now, investigate later."
- "Let me just try changing X."
- Several changes at once before running anything.
- Proposing fixes before reading the full error or reproducing it.
- Skipping the test because you will "check it manually".
- One more attempt after two or more failures.

## React Native and Android tools

### Logs

```sh
adb devices                                   # device or emulator is connected
adb logcat -c                                 # clear old output, then reproduce
adb logcat ReactNativeJS:V AndroidRuntime:E *:S   # JS console output and Java/Kotlin crashes only
adb logcat -b crash                           # crash buffer
adb logcat --pid=$(adb shell pidof -s <applicationId>)   # one app (bash syntax)
```

- JavaScript `console.*` output appears under the `ReactNativeJS` tag. A native crash shows a
  `FATAL EXCEPTION` block from `AndroidRuntime`, or a native `signal` backtrace for C++ crashes.
- Metro's terminal shows bundling errors and JS logs in development builds. Restart with a clean cache when a
  change does not show up or modules resolve strangely: `npx expo start --clear`.
- Release builds minify JavaScript; map stack traces with the source map produced by the build instead of
  guessing from minified names.

### Device and Metro connection

- Emulator cannot reach Metro at `10.0.2.2`: run `adb reverse tcp:8081 tcp:8081` and point the development
  server at `localhost:8081`. Do not change app code or firewall rules for it.
- A native module "not found" or "doesn't exist" at runtime usually means the installed build predates the
  module: rebuild the development build (`npx expo run:android`). Expo Go does not contain our native modules.
- Google Play Billing errors on an emulator (for example a disconnected service or a failed product query)
  often mean the image has no Google Play services or no signed-in tester. Confirm on a Play-enabled image
  or a real device before debugging app code.

### Dependency and native build failures

Check these before reading Gradle internals:

1. `pnpm install --frozen-lockfile` ran after the last lockfile change. With the hoisted layout, packages
   dropped from the lockfile can stay in `node_modules` and get autolinked.
2. `npx expo install --check` reports no SDK version mismatches.
3. Autolinking output lists only expected modules: `android/build/generated/autolinking/` and
   `ExpoModulesPackageList.kt`. Unexpected entries (for example auto-installed optional peers) come from
   `node_modules`, not from your code.
4. Regenerate native code: `npx expo prebuild --platform android --clean`. Never hand-edit generated
   `android/`; fix it through `app.config.ts` or a config plugin.
5. Rerun the failing Gradle task with `--stacktrace` (add `--info` only if needed) and read the first error.

Windows-specific (local Android builds):

- `build.ninja still dirty after 100 tries`, missing object files or paths that look truncated: the
  260-character `MAX_PATH` limit. The app must use pnpm `nodeLinker: hoisted` and `autoInstallPeers: false`
  in `pnpm-workspace.yaml`, Windows long paths enabled, and Android SDK CMake 3.31.6 (bundles a newer Ninja)
  through `android.cmakeVersion=3.31.6`. Keep the repository in a short path.
- Gradle daemons or file locks after a failed build: `cd android && ./gradlew --stop`, then rebuild.
- Signing or release guard failures: test them with `gradlew --dry-run <task>` (seconds, no compile). Never
  print signing values while debugging.

### Flaky tests

Fixed sleeps and races cause most flakiness. Wait for the real condition (`findBy*`, `waitFor`, fake timers,
Maestro `extendedWaitUntil`). Technique:
`.agents/vendor/superpowers/skills/systematic-debugging/condition-based-waiting.md`.

## Record the lesson

When a bug teaches a rule that would prevent a whole class of defects, add one short entry to
`.agents/BEST_PRACTICES.md` in the same change: the rule, the reason, and where it applies.

Full process and supporting techniques: `.agents/vendor/superpowers/skills/systematic-debugging/SKILL.md`
(also `defense-in-depth.md`).

Sources: [obra/superpowers](https://github.com/obra/superpowers) systematic-debugging (MIT, adapted); Android
and React Native specifics written by BT Labs from `.agents/BEST_PRACTICES.md` and the Android `adb` and
React Native documentation.
