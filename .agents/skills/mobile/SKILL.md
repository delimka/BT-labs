---
name: mobile
description: Use when creating, changing, upgrading or reviewing a BT Labs mobile app built with React Native and Expo, including scaffolding, project layout, local data, config plugins and native configuration, ads, purchases, Expo SDK upgrades and local Android builds.
---

# Mobile apps with React Native and Expo

Expo SDK APIs and config change between SDK versions and may differ from your training data. Before using an
API or config option, open the docs for the SDK version installed in the app (https://docs.expo.dev, select the
matching version; append `.md` to a page URL for a plain-text copy). The facts below were checked on 2026-12-10
against Expo SDK 58.

BT Labs overrides for any vendored Expo or Callstack text: no EAS Build, Update, Submit or other paid services;
no `@latest` or unpinned `npx --yes <tool>@latest` commands (pin the version you run); builds run locally with
Gradle.

## Start a new app

1. Start from the BT Labs starter (https://github.com/delimka/bt-expo-starter, Expo SDK 58, React Native 0.88, pnpm 11). It
   already solves SQLite storage, AdMob with UMP consent, a Pro purchase, release signing and release guards.
   Follow its README section "Start a new product from this template".
2. Keep app repositories outside OneDrive and out of paths with spaces; both break `node_modules` and Gradle.
3. Only if the starter cannot be used, scaffold with a pinned version and then copy the starter's
   `pnpm-workspace.yaml`, `.npmrc` and `plugins/`:

   ```sh
   pnpm create expo-app@<pinned-version> <app-name> --template default
   ```

4. Record the Expo SDK version in the app's README.

## Packages

- pnpm 11. Commit `pnpm-lock.yaml`. Required `pnpm-workspace.yaml` settings on Windows:
  `nodeLinker: hoisted`, `autoInstallPeers: false`, `saveExact: true` (pnpm 11 ignores `save-exact` in
  `.npmrc`). The isolated layout pushed native paths past 260 characters, and auto-installed optional peers
  (reanimated, worklets) were autolinked at versions the SDK does not expect.
- Expo SDK packages: `npx expo install <package>` so versions match the SDK. Everything else: `pnpm add`.
- Required peers are not auto-installed. Declare each one explicitly (the starter does this for
  `@react-native/jest-preset`).
- Adding a package must not re-resolve unrelated ones. Read the whole lockfile diff, keep only the new
  package's entries, and confirm with `pnpm install --frozen-lockfile`.
- Before adding a package: does an installed one cover it? Does it ship a config plugin and support the New
  Architecture? What does it add to bundle and app size (see the `performance` skill)? Free and open source
  only.
- Run `npx expo install --check` after SDK upgrades and before releases.

## Project layout

Follow the existing layout of the app. The starter groups code by feature under `src/` (`src/app/` routes,
`src/db/`, `src/ads/`, `src/billing/`, `src/ui/`). For code that has no home yet:

- `src/app/` holds Expo Router routes only; every file there becomes a route. Keep route files thin: read
  params, render a screen.
- Large screen bodies go in `src/screens/<name>/`, with their private components beside them.
- Reusable UI goes in `src/ui/` (or `src/components/` in a new app): one named export per file.
- Pure logic lives in React-free modules (controllers, `db/` functions) so it can be unit tested without
  rendering. The starter's `billing/pro-controller.ts` is the pattern.
- `StyleSheet.create` at the bottom of the component file, not in a separate styles file.
- Platform files (`foo.android.tsx`) always need a default `foo.tsx` with identical props.
- Use the `@/` alias for `src/` imports. Keep `index.ts` re-exports small; a barrel that re-exports many
  modules pulls all of them into startup.

Do not restructure an existing app to match this list. See
`.agents/vendor/expo-skills/plugins/expo/skills/expo-project-structure/SKILL.md` for the full rationale.

### One owner for every piece of code

- Code belongs to the feature that owns its meaning (for example `src/billing/`, `src/db/`, `src/<feature>/`).
  `src/lib/` holds only small helpers that no feature owns; it is not a place for "shared" code by default.
- Before writing a function, search `src/` for one that already does it (name, then behaviour: date math,
  formatting, validation). Extend the owner's function instead of writing a second one.
- A type lives with the code that owns it. A type used by one file stays in that file. No project-wide
  `types.ts`; never declare a second type with the same shape. Use `import type` for type-only imports.
- One source for each value: strings in the i18n files, colours and spacing in the theme, domain data in its
  owning data module. Screens read them; they do not repeat them.

Before reporting a task done, check your diff: logic that does not need React moves out of screens into the
owning feature module, and no new function duplicates an existing one.

## Architecture

- TypeScript strict. No `any` without a comment explaining why.
- Expo Router for navigation. New Architecture is always on; do not add `newArchEnabled`.
- React Compiler is enabled in the starter (`experiments.reactCompiler`). Do not add manual `useMemo`,
  `useCallback` or `React.memo` without a measured problem.
- Offline first: user data stays on the device in `expo-sqlite`. Add tables as new migrations; never edit a
  migration that has shipped. For key-value data use `expo-sqlite/kv-store` (AsyncStorage-compatible API) or
  `expo-sqlite/localStorage/install` instead of adding AsyncStorage.
- Remote state, if a product needs the network, is owned by TanStack Query; no fetching in arbitrary
  `useEffect` calls. Every request has a timeout and explicit error handling, and the app still works offline.
- Show storage and network errors to the user in plain words; never swallow them.

## Native configuration: config plugins only

`android/` is generated by `npx expo prebuild` (Continuous Native Generation) and is Git-ignored. Never edit
it by hand: the next clean prebuild deletes the change.

1. Prefer a value in `app.config.ts` (`android.blockedPermissions`, `android.package`, plugin options).
2. Otherwise, use the library's config plugin or `expo-build-properties`.
3. Otherwise, write a local plugin in `plugins/` with `expo/config-plugins` mods (`withAndroidManifest`,
   `withAppBuildGradle`, `withGradleProperties`). Plugins are synchronous and idempotent: mark generated blocks
   (the starter uses `// @generated bt-...`) so a rerun does not duplicate them.
4. Verify with `npx expo prebuild --platform android --clean`, then read the generated file you targeted.

Examples: the starter's `plugins/with-release-signing.js` and `plugins/with-release-checks.js`. API reference:
`.agents/vendor/expo-skills/plugins/expo/skills/expo-module/references/config-plugin.md`. Writing a native
module (Kotlin) is a last resort that needs CTO agreement; follow
`.agents/vendor/expo-skills/plugins/expo/skills/expo-module/SKILL.md` and its `create-expo-module` scaffold.

## Development builds

Expo Go is not supported: ads, billing and other native modules do not run there.

```sh
pnpm install --frozen-lockfile
pnpm android          # npx expo run:android: builds and installs the development build
pnpm start            # Metro only, for an installed development build
```

- If the emulator cannot reach Metro at `10.0.2.2`, run `adb reverse tcp:8081 tcp:8081` and set the
  development server to `localhost:8081`. Do not change app code or firewall rules for it.
- Open a route directly in a running app through its scheme:
  `adb shell am start -W -a android.intent.action.VIEW -d "<scheme>://settings" <package>`.
- Read native errors with `adb logcat` and JavaScript errors in the Metro terminal.

## Ads and purchases

- Ads: `react-native-google-mobile-ads` with its config plugin. Development builds always use Google's test
  ad units. Request consent through Google UMP before loading ads for EEA and UK users.
- Purchases: Google Play Billing through a free, open-source library (`expo-iap` in the starter). Unlock Pro
  and hide ads immediately after purchase; support restore after reinstall.
- Every purchase outcome (purchased, pending, unknown, error) clears the busy state. Pending is a normal Play
  outcome, and a later `purchased` event must still unlock.
- Store calls have app-level timeouts. Time the purchase sheet only while the app is in the foreground.
- A cached entitlement never overwrites a fresher store answer.
- Keep purchase logic in a React-free controller and test each outcome against a mocked store.

## Upgrading the Expo SDK

Upgrade one SDK version at a time, on a branch, from a clean working tree.

1. Read the release notes for the target SDK (`https://expo.dev/changelog/sdk-<N>`), including "Known
   regressions" and "Upgrading your app". Note removed APIs that the app uses.
2. Install the exact target version: `pnpm add expo@<exact-version>`.
3. Align SDK packages: `npx expo install --fix`, then `npx expo install --check`.
4. Run diagnostics with a pinned version: `npx expo-doctor@<pinned-version>`. Restore any required peer it
   reports missing.
5. Review the whole lockfile diff. Remove stale workarounds: `expo.install.exclude` entries in
   `package.json`, files in `patches/`, pnpm overrides and `minimumReleaseAgeExclude` entries.
6. Regenerate native code: `npx expo prebuild --platform android --clean`.
7. Verify: `pnpm install --frozen-lockfile`, type check, lint, tests, a development build exercising
   changed features on the emulator, and a release build (see Builds).
8. Update the SDK version in the README and versioned docs links (`docs.expo.dev/versions/v<N>.0.0/`).

Deprecated or removed packages (checked against Expo docs and changelogs on 2026-12-10):

| Old | Use instead | Status |
|---|---|---|
| `expo-av` | `expo-audio`, `expo-video` | Removed from the SDK in SDK 55 |
| `expo-permissions` | `getPermissionsAsync`/`requestPermissionsAsync` of each module | Removed long ago |
| `InteractionManager` (React Native) | Defer work explicitly (see `performance`) | Removed in SDK 58 (RN 0.88) |
| `@react-native-async-storage/async-storage` | `expo-sqlite/kv-store` | BT Labs preference, not deprecated |

Migration guides: `.agents/vendor/expo-skills/plugins/expo/skills/expo-upgrade/references/` (for example
`expo-av-to-audio.md`, `expo-av-to-video.md`, `react-19.md`). Check each against the target SDK's changelog.

Version notes:

- SDK 58 requires Node.js 22.13+ (22 line), 24.3+ (24 line) or 26+; odd-numbered Node releases are not
  supported.
- SDK 58 enables R8 minification in release builds by default. Keep it on; fix breakages with keep rules
  added through a config plugin.
- SDK 56 made Hermes V1 the default engine. Keep the SDK's default engine; do not opt out to work around a bug
  without CTO agreement. If an app is still on SDK 57, use `expo@57.0.17` or later (Hermes V1 memory and
  development startup regressions).

## Builds

Android builds run locally on Windows. iOS is deferred.

```sh
pnpm install --frozen-lockfile
npx expo prebuild --platform android --clean
cd android
./gradlew --dry-run :app:bundleRelease   # release guards fail here in seconds, without compiling
./gradlew bundleRelease                  # Windows cmd: gradlew.bat bundleRelease
```

- Always run a frozen install before a native build that will be verified or shipped. With the hoisted layout,
  packages dropped from the lockfile stay in `node_modules` and can be autolinked. After a build, check
  `android/build/generated/autolinking/` and `ExpoModulesPackageList.kt` for unexpected modules.
- Use Android SDK CMake 3.31.6 (Ninja 1.12.1) through `android.cmakeVersion=3.31.6` in the user's
  `~/.gradle/gradle.properties`, with Windows long paths enabled. CMake 3.22.1 bundles Ninja 1.10.2, which
  failed on long generated C++ object paths. After changing CMake, delete only `android/app/.cxx` and
  `android/app/build`.
- Release guards (starter plugins) fail release tasks while signing is missing, while Google's sample AdMob
  IDs remain, or while the privacy policy URL is empty. Debug builds keep the sample values. Test a missing
  property with an empty command-line value (`-PBT_UPLOAD_STORE_PASSWORD=`); never print signing values.
- The upload keystore and its passwords stay outside every repository, in `~/.gradle/gradle.properties` or
  environment variables.

## App rules

- Request only the Android permissions a feature uses, at the moment it needs them. Remove permissions that
  libraries add but the app does not need (`android.blockedPermissions`), and review the merged manifest.
- Do not add analytics, ads or network SDKs that the PRD and the Data safety form do not cover.
- English first; other languages per product.

## Verification

Run type check, lint and tests, then exercise the changed flow in a development or release build on an Android
emulator or device through its normal entry point. Report what ran on which device, and separate a working
integration from a stub or a build-only result.

Sources: adapted from [expo/skills](https://github.com/expo/skills) (`expo-upgrade`, `expo-project-structure`,
`expo-module`; MIT, commit d7589dd), with facts checked against [Expo docs](https://docs.expo.dev) and the
[Expo changelog](https://expo.dev/changelog); BT Labs lessons from `.agents/BEST_PRACTICES.md`. Written in our
own words; see `.agents/THIRD_PARTY_NOTICES.md`.
