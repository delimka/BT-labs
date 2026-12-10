---
name: performance
description: Use when a React Native / Expo app feels slow or janky, starts slowly, grows in memory, has a large download or bundle size, before adding a heavy dependency, or when reviewing code for performance. Measure first, then change one thing and re-measure.
---

# Performance

## Rule: measure first

No optimization without a number. A change that does not improve a measured metric is reverted.

1. **Baseline.** Pick one metric for the reported problem (table below) and measure it 5 times; record the
   median, device, Android version, build type and app version.
2. **Change one thing**, chosen from the evidence (profiler, Atlas, gfxinfo), not from a general list.
3. **Re-measure** the same way on the same device and build type.
4. **Keep or revert.** Report before and after, for example "cold start 1,840 ms to 1,310 ms (median of 5,
   release, Pixel 6a emulator, API 35)".

Measure release builds: development builds run unminified JavaScript with debug checks and are not
representative. `npx expo run:android --variant release` needs the local signing values (see the `mobile`
skill). For a quick JavaScript-only check, run Metro with `npx expo start --no-dev --minify`. Prefer a
low-end device or emulator profile; our users do not all have flagships.

Do not suggest memoization, state-library changes or rewrites without a measured render or frame problem.
React Compiler is already enabled in the starter. Check the installed library version before suggesting an
API-specific fix (for example FlashList v2 no longer uses `estimatedItemSize`).

## Measure

| Problem | Metric | How (no new dependency) |
|---|---|---|
| Slow start | Cold start, time to first frame | `adb shell am force-stop <pkg>` then `adb shell am start -W -n <pkg>/.MainActivity`; read `TotalTime`. Cold starts only. |
| Slow start, data screen | Time until the first screen shows real data | Temporary log with a timestamp when the first data render commits; remove before commit |
| Janky scroll or animation | Janky frames, percentiles | `adb shell dumpsys gfxinfo <pkg> reset`, perform the interaction, `adb shell dumpsys gfxinfo <pkg>` |
| Slow interaction | Commit durations, re-render counts | React Native DevTools Profiler (press `j` in Metro), record only the interaction |
| Memory growth | PSS over repeated actions | `adb shell dumpsys meminfo <pkg>` before and after repeating the flow 10 times; Android Studio Memory Profiler for detail |
| Large JS bundle | Module sizes | Expo Atlas (below) |
| Large download | Download size per device | `bundletool get-size total --apks=app.apks` (see `store-release` for building `app.apks`) |

Expo Atlas, with pinned versions (PowerShell: `$env:EXPO_ATLAS='true'` before the command):

```sh
EXPO_ATLAS=true npx expo export --platform android
npx expo-atlas@<pinned-version> .expo/atlas.jsonl
```

Write the largest modules and the bundle size in the report as text, so the next agent can compare.

## Fixes by evidence

Apply a fix only when the measurement points to it.

**Lists and scrolling**

- Long or unbounded lists use `FlatList` (or `SectionList`), never `ScrollView` with `.map()`.
- Provide `keyExtractor` with stable IDs; keep `renderItem` components small; add `getItemLayout` when rows
  have a fixed height.
- Consider FlashList or Legend List only after measuring `FlatList` as the bottleneck; it is a new dependency
  (AGENTS.md rule 9). See `references/js-lists-flatlist-flashlist.md`.

**Re-renders**

- Profile first. If a context or store update re-renders large subtrees, split the context or move state
  closer to where it is used before reaching for a new state library.
- Heavy typing in forms: uncontrolled `TextInput` (`references/js-uncontrolled-components.md`).
- Expensive derived values during typing or filtering: `useDeferredValue` (`references/js-concurrent-react.md`).

**Startup**

- Keep module top level cheap: no heavy synchronous work, large JSON parsing or database reads at import time.
- Load only the first screen's data before the first render; defer the rest until after it. `InteractionManager`
  is removed in SDK 58; schedule deferred work explicitly (for example after the first screen's effect runs).
- Import functions directly instead of through barrels that re-export a whole library
  (`references/bundle-barrel-exports.md`).
- SQLite: index the columns used in `WHERE` and `ORDER BY` for the startup queries; read pages, not whole
  tables.
- Ads and other SDKs initialize after consent and after the first screen, never before it.

**Bundle and app size**

- Before adding a dependency, compare Atlas output and AAB size with and without it; record both in the task
  handoff.
- Replace heavy libraries with platform APIs where Hermes supports them (`Intl`, date formatting). Check
  Hermes support before removing a polyfill (`references/native-sdks-over-polyfills.md`).
- Images: ship them at the size they are displayed; prefer WebP for large raster assets.
- R8 minification is on by default in Expo SDK 58 release builds. Keep it; fix a library that breaks with keep
  rules added through a config plugin (`references/bundle-r8-android.md`).
- React Native 0.79+ already ships the Android JS bundle uncompressed for Hermes memory mapping; nothing to do
  on current SDKs (`references/bundle-hermes-mmap.md` applies to older versions only).

**Memory**

- Every subscription, listener, timer and interval started in an effect is cleaned up in its return function.
- Do not keep growing arrays or caches in module scope. See `references/js-memory-leaks.md`.

**Animations**

- Animate `transform` and `opacity`; use the native driver or Reanimated worklets. Reanimated is a native
  dependency that the starter deliberately does not include; adding it needs a reason and an SDK-matched
  version via `npx expo install`.

## After release

Watch Android vitals in Play Console (for example crash rate and ANR rate). A regression in
vitals gets a task with the metric and the affected app version.

## Deeper reading

Vendored reference set (MIT):
`.agents/vendor/callstack-agent-skills/skills/react-native-best-practices/`. Start with its `SKILL.md`
"Problem → Skill Mapping" table, then the matching file in `references/`. BT Labs overrides for that
material:

- Do not install `agent-device`, `@callstack/inspector`, Flashlight, Ruler, Emerge Tools or
  `react-native-performance` without a written reason and CTO agreement (new dependency or external service).
- Its iOS commands do not apply (iOS is deferred). Its `EXPO_UNSTABLE_ATLAS` variable is outdated; use
  `EXPO_ATLAS`.
- Re.Pack, remote code splitting and Turbo Module authoring are out of scope for our apps.

Sources: adapted from [callstackincubator/agent-skills](https://github.com/callstackincubator/agent-skills)
`react-native-best-practices` (MIT, commit 59e9d17), with facts checked against
[Expo: analyzing bundles](https://docs.expo.dev/guides/analyzing-bundles/), the
[Expo SDK 58 changelog](https://expo.dev/changelog/sdk-58) and
[bundletool](https://developer.android.com/tools/bundletool). Written in our own words; see
`.agents/THIRD_PARTY_NOTICES.md`.
