---
name: store-release
description: Use when preparing an Android release build, checking Google Play requirements and policies (target API, 16 KB page size, Data safety, advertising ID, account deletion, families), writing a Play store listing, or preparing a release approval request.
---

# Store release

Google Play requirements and policies change. Every dated fact below was checked on 2026-12-10; before a
release, re-open the linked page and update this file if it changed. Releasing and publishing need Founder
approval (AGENTS.md rule 2). Uploading to the internal testing track is allowed for verification. Closed or
open testing (it reaches external testers), production rollout and any public listing text or graphics need
Founder approval first.

## 1. Current Play requirements

| Requirement | Value on 2026-12-10 | Source |
|---|---|---|
| Target API for new apps and updates | API 36 (Android 16) since 2026-08-31; the extension window ended 2026-11-01 | [Target API](https://developer.android.com/google/play/requirements/target-sdk) |
| 16 KB memory pages | Apps targeting API 35+ must support 16 KB pages on 64-bit devices. From 2027-02-01, updates without support cannot be released | [Page sizes](https://developer.android.com/guide/practices/page-sizes) |
| New personal developer accounts (created after 2023-11-13) | A closed test with at least 12 testers opted in for 14 consecutive days before applying for production | [Play Console Help](https://support.google.com/googleplay/android-developer/answer/14151465) |
| Artifact | Android App Bundle (`.aab`), signed with the upload key; Play App Signing holds the app signing key | Play Console |

Plan the closed test early: 14 days of real testers is on the critical path to the first production release.

## 2. Release build

Run from the app repository (see the `mobile` skill for Windows build setup).

1. Increment `version` (versionName) and `androidVersionCode` in `app.config.ts`. A version code can be
   uploaded only once.
2. Confirm product values are final: package name (permanent after the first upload), AdMob app and unit IDs,
   billing product ID, privacy policy URL.
3. Build from a clean state:

   ```sh
   pnpm install --frozen-lockfile
   npx expo install --check
   pnpm typecheck && pnpm lint && pnpm test
   npx expo prebuild --platform android --clean
   cd android
   ./gradlew --dry-run :app:bundleRelease   # release guards: signing, sample AdMob IDs, privacy policy URL
   ./gradlew bundleRelease
   ```

4. Check autolinking output (`android/build/generated/autolinking/`, `ExpoModulesPackageList.kt`) for modules
   that `package.json` does not list.
5. Confirm the bundle is signed with the upload key, not the debug key:
   `keytool -printcert -jarfile app/build/outputs/bundle/release/app-release.aab`.
6. Confirm the target API in the built bundle: `bundletool dump manifest --bundle=<aab>` and read
   `android:targetSdkVersion`.
7. No debug flags, development menus or test ad unit IDs in the release build. The release guards cover the
   starter's known template values; check anything new by hand.

## 3. 16 KB page-size check

Needed whenever the app ships native libraries (every React Native app does). `bundletool` is a free Google
tool (Apache-2.0) distributed as a JAR from [GitHub releases](https://github.com/google/bundletool/releases):
pin the version you download and record its SHA-256. Use `zipalign` from Android SDK Build-Tools 35.0.0 or
later.

```sh
java -jar bundletool-all-<version>.jar dump config --bundle=app-release.aab | grep -i alignment
# expect PAGE_ALIGNMENT_16K
java -jar bundletool-all-<version>.jar build-apks --bundle=app-release.aab --output=app.apks
# app.apks is a ZIP archive; extract it (PowerShell Expand-Archive needs the file renamed to .zip)
zipalign -c -P 16 -v 4 <each extracted APK that contains lib/arm64-v8a or lib/x86_64>
# last line must be "Verification successful"
```

- `build-apks` without `--ks` signs the test APKs with a debug key. That is fine for this check; never upload
  them.
- Only 64-bit ABIs (`arm64-v8a`, `x86_64`) matter. Without `-P 16`, zipalign checks 4 KB alignment.
- Android Studio's APK Analyzer (Build > Analyze APK) shows an Alignment column as a visual alternative.
- A misaligned `.so` must be rebuilt by its owner: update or replace the library. Repackaging does not fix
  it. Find the source with `find node_modules -name "<lib>.so"`.
- Optional runtime check: boot an emulator with a "16 KB Page Size" system image, confirm
  `adb shell getconf PAGE_SIZE` prints `16384`, install the APKs and exercise the main flows.

## 4. Merged manifest and permissions

Libraries add permissions and components at build time, so review the merged release manifest, not
`app.config.ts`.

- Every permission has a reason in the app README. Remove unused ones with `android.blockedPermissions`.
- Restricted or sensitive permissions need a feature that requires them and usually a Play declaration:
  SMS and call log, `MANAGE_EXTERNAL_STORAGE`, `QUERY_ALL_PACKAGES`, background location,
  `SCHEDULE_EXACT_ALARM`/`USE_EXACT_ALARM`, foreground service types, accessibility services, broad photo and
  video access (prefer the Android Photo Picker). Read the current Play policy for any that is present.
- [Advertising ID](https://support.google.com/googleplay/android-developer/answer/6048248): apps targeting
  API 33+ that use it need `com.google.android.gms.permission.AD_ID` (the Google Mobile Ads SDK merges it). The Play Console Advertising ID declaration must match the merged
  manifest: if the app has no ads and nothing uses the ID, block the permission and answer "no".
- Prominent disclosure and runtime consent before collecting personal or sensitive data that users would not
  expect.

## 5. Policy audit (App content in Play Console)

Prepare answers with the Legal role; they go to the Founder with the release request.

- **Privacy policy:** a live `https://` URL, accurate for this app and every SDK; linked in the app and in
  Play Console. Required for apps with ads.
- **Data safety:** declare what the app and every SDK collect or share. Use each SDK's published disclosure;
  for example, Google's [Mobile Ads SDK disclosure](https://developers.google.com/admob/android/privacy/play-data-disclosure)
  lists IP address (approximate location), app interactions, diagnostics and device or other IDs. Answers
  must match the merged manifest. All developers answer the data deletion questions.
- **[Account deletion](https://support.google.com/googleplay/android-developer/answer/13327111):** if the app
  lets users create an account (including through an external flow), it needs an in-app deletion path and a
  web link, and the account's data must be deleted. Accounts created and used only offline are not app
  accounts.
- **Login for review:** if any feature is behind a login, provide working demo credentials in Play Console.
- **Ads:** the "contains ads" declaration is accurate; EEA and UK users see the UMP consent prompt before
  ads load.
- **Target audience and Families:** take the audience from the PRD. If children are in the target audience,
  the [Families policy](https://support.google.com/googleplay/android-developer/answer/11043825) applies: only
  ad SDKs self-certified for the Families Ads Program, and no advertising ID or other listed identifiers sent
  from children (mixed-audience apps send none by default). That needs Legal review and Founder approval
  before any work.
- **Content rating:** complete the questionnaire truthfully for the shipped app.
- **Billing:** digital goods (Pro unlock) use Google Play Billing; purchases restore after reinstall.

The vendored `play-policy-insights` skill lists the same domains (data safety, account and identity,
permission hygiene): `.agents/vendor/android-skills/play/play-policy-insights/SKILL.md`. Its scanner scripts
were not vendored; use it as a checklist.

## 6. Store listing

Limits confirmed in Play Console Help on 2026-12-10:

| Asset | Limit |
|---|---|
| App name | 30 characters |
| Short description | 80 characters |
| Full description | 4,000 characters |
| App icon | 512 x 512 px, 32-bit PNG with alpha, up to 1,024 KB |
| Feature graphic | 1,024 x 500 px, JPEG or 24-bit PNG without alpha |
| Phone screenshots | 2 to 8; each side 320 to 3,840 px; long side at most 2.3 times the short side; up to 8 MB each |

- Text and graphics match the shipped app; no claims the app cannot back, no keyword stuffing, no ranking
  or "best" claims without a source (AGENTS.md rule 7).
- Listing text and graphics are public content: show the exact files to the Founder for approval.

Sources: [Create and set up your app](https://support.google.com/googleplay/android-developer/answer/9859152),
[Preview assets](https://support.google.com/googleplay/android-developer/answer/9866151).

## 7. Rollout

1. Upload the AAB to internal testing, install it from Google Play on a real device, and run the main flows:
   clean install, offline use, data surviving restart and update from the previous version, ads with consent,
   Pro purchase and restore.
2. Review the pre-launch report and Android vitals when Play provides them.
3. For a new personal account, run the closed test (12+ testers, 14 consecutive days) before applying for
   production.
4. Request Founder approval with: version name and code, AAB SHA-256, target API, 16 KB check result,
   permission list, Data safety and content rating answers, listing files, test evidence, known issues.
5. After approval, roll out to production in stages and watch crashes and ANRs in Android vitals.

Sources: adapted from [android/skills](https://github.com/android/skills) `play/play-policy-insights`
(Apache-2.0, commit 3b5552a, policy domains only) and
[callstackincubator/agent-skills](https://github.com/callstackincubator/agent-skills)
`react-native-best-practices/references/native-android-16kb-alignment.md` (MIT, commit 59e9d17); facts checked
against Android Developers and Play Console Help pages linked above. Written in our own words; see
`.agents/THIRD_PARTY_NOTICES.md`.
