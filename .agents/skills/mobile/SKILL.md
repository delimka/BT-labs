---
name: mobile
description: Use when creating, changing or reviewing a BT Labs mobile app built with React Native and Expo, including scaffolding, UI, local data, native modules, ads, purchases and Android builds.
---

# Mobile apps with React Native and Expo

Expo SDK APIs and config change between SDK versions and may differ from your training data. Before using an
API or config option, check the docs for the SDK version installed in the app (https://docs.expo.dev, select
the matching version).

## Scaffolding

```sh
pnpm create expo-app@latest <app-name> --template default
```

- Package manager: pnpm. Commit `pnpm-lock.yaml`.
- Exact versions: add `save-exact=true` to the app's `.npmrc`. Install Expo SDK packages with
  `npx expo install <package>` so versions match the SDK; install everything else with `pnpm add`.
- Run `npx expo install --check` after SDK upgrades and before releases.
- Record the Expo SDK version in the app's README.

## Architecture

- TypeScript strict. No `any` without a comment explaining why.
- Expo Router for navigation.
- Use development builds (`npx expo run:android`). Do not rely on Expo Go: ads, purchases and other native
  modules do not run there.
- Native configuration goes through `app.config.ts` and config plugins. Treat the generated `android/` folder
  as build output (continuous native generation) unless a task explicitly requires a committed native project.
- Offline first: user data stays on the device (`expo-sqlite`) unless the product requires otherwise.
- Remote state, if any, is owned by TanStack Query; do not fetch in arbitrary `useEffect` calls.
- Prefer libraries that ship an Expo config plugin and support the New Architecture. Check this before adding one.

## Ads and purchases

- Ads: `react-native-google-mobile-ads` with its config plugin. Use Google test ad unit IDs in development.
  Request consent through Google UMP before loading ads for EEA and UK users.
- Purchases: Google Play Billing through a free, open-source library. Hide ads and unlock Pro immediately after
  purchase, and support restoring purchases after reinstall.

## Builds

```sh
npx expo prebuild --platform android --clean
cd android && ./gradlew bundleRelease
```

- Android builds run locally on Windows. iOS is deferred.
- The upload keystore and its passwords stay outside every repository and are passed through local
  environment variables or `~/.gradle/gradle.properties`.

## App rules

- Request only the Android permissions a feature uses, at the moment it needs them. Remove permissions that
  libraries add but the app does not need.
- Do not add analytics, ads or network SDKs that the product requirements and the Data safety form do not
  cover.
- English first; other languages per product.

## Verification

Run type check, lint and tests, then exercise the changed flow in a development or release build on an Android
emulator or device through its normal entry point. Report what ran on which device, and separate a working
integration from a stub or a build-only result.
