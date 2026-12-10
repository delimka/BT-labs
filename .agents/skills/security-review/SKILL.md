---
name: security-review
description: Use for changes touching permissions, local data storage, purchases, ads, analytics or other SDKs, network calls, file import/export, deep links, intents, WebViews, native code or config plugins, new dependencies, any backend endpoint, and before every release.
---

# Security review

Organise the review by the OWASP MASVS v2 control groups and cite control IDs in findings. MASVS and MASTG are
CC-BY-SA-4.0: link to them and cite IDs, do not copy their text.

- Control page: `https://mas.owasp.org/MASVS/controls/<ID>/` (for example `MASVS-STORAGE-1`). Each page lists
  the matching MASTG tests; cite the specific test URL when one applies.
- Index: https://mas.owasp.org/MASVS/ and https://mas.owasp.org/MASTG/

## Step 1: inspect what actually ships

Review the generated project, not only `app.config.ts`. Libraries add permissions, components and metadata
through their manifests and config plugins.

```sh
npx expo prebuild --platform android --clean
cd android && ./gradlew :app:processReleaseMainManifest
```

Read the merged release manifest. With the starter's Android Gradle Plugin it is
`android/app/build/intermediates/merged_manifest/release/processReleaseMainManifest/AndroidManifest.xml`
(checked 2026-12-10); other plugin versions may move it, so search `intermediates/` for `merged_manifest`. Note every `uses-permission`,
every `activity`, `service`, `receiver` and `provider`, and every `meta-data` entry. Fix problems through
`app.config.ts` (`android.permissions`, `android.blockedPermissions`) or a config plugin, never by editing
generated `android/`.

Also inspect the JavaScript bundle (`npx expo export --platform android`, then search the output) for keys,
tokens and URLs that should not be there.

## Step 2: checklist by MASVS group

### STORAGE (MASVS-STORAGE-1, MASVS-STORAGE-2)

- What personal or sensitive data does the app store? SQLite (`expo-sqlite`), AsyncStorage or
  `expo-sqlite/localStorage`, files and MMKV are plain files in the app sandbox: fine for ordinary app data,
  not for credentials or tokens. Use `expo-secure-store` (Android Keystore-backed) for secrets.
- `android:allowBackup` defaults to `true` (Expo `android.allowBackup`). Decide deliberately: backup is
  useful for user data, but exclude tokens and anything that must not move to another device.
- No secrets or personal data in logs: search for `console.log`, `console.warn` and `Log.` calls that print
  tokens, purchase receipts, emails or user content. Strip debug logging from release builds.
- Exported files (backups, CSV, shares) go where the user chose, through the system share sheet or document
  picker, not to world-readable external storage.
- Clipboard: do not copy secrets; the clipboard is readable by other apps and keyboards.

### CRYPTO (MASVS-CRYPTO-1, MASVS-CRYPTO-2)

- No home-made cryptography and no hard-coded keys. Keys come from the platform keystore.
- Random values for security use a cryptographic source (`expo-crypto`), not `Math.random`.

### AUTH (MASVS-AUTH-1, MASVS-AUTH-2, MASVS-AUTH-3)

- Applies only when the app has accounts or a backend. Authorization is enforced on the server; the client
  is never trusted to decide what it may access.
- Purchase state: where a server exists, verify purchases server-side. Without a server, rely on Google
  Play's answer and never let a cached entitlement override a fresher store answer.
- Biometric or PIN locks must protect a keystore key, not just show a screen.

### NETWORK (MASVS-NETWORK-1, MASVS-NETWORK-2)

- HTTPS only. Cleartext traffic is off by default from Android 9; check that no library or config
  (`expo-build-properties` `usesCleartextTraffic`, a `network_security_config`) turns it on for release.
  React Native debug builds allow cleartext for Metro; confirm the release manifest does not.
- Every network call has a timeout and explicit error handling (AGENTS.md rule 10).
- No network call that the PRD does not require.

### PLATFORM (MASVS-PLATFORM-1, MASVS-PLATFORM-2, MASVS-PLATFORM-3)

Intents, components and permissions (from Google's Android security skills):

- Every component in the merged manifest is `android:exported="false"` unless another app must reach it.
  Exported ones (launcher activity, deep-link activity) are expected; review each one's intent filters.
- Exported content providers have `readPermission` and `writePermission`. `grantUriPermissions` is scoped
  to a specific path, never `pathPrefix="/"`. File sharing uses a `FileProvider` with narrow paths.
- Incoming data from deep links, intents, notifications and shared files is untrusted: validate route
  params and payloads before use, and never forward a received intent to an internal component.
- `PendingIntent`s (notifications, alarms, widgets) use `FLAG_IMMUTABLE`. A mutable one needs an explicit
  target component. Check native code and config plugins we write; for libraries, check their changelogs.
- Permissions: request only what the feature uses, at the moment it is needed, and handle denial and
  permanent denial (link to app settings). Pick images with the Photo Picker (zero permissions), not
  `READ_MEDIA_IMAGES` or `READ_EXTERNAL_STORAGE`. Block permissions a library adds but the app does not use.
- Custom permissions, if any, use `protectionLevel="signature"`.
- WebViews: load only our own or trusted HTTPS content; JavaScript and file access off unless needed; no
  bridge exposed to remote pages.
- Sensitive screens (secrets, payment details) consider `FLAG_SECURE` to block screenshots and the recents
  thumbnail.

Detail for native code: `.agents/vendor/android-skills/security/android-intent-security/SKILL.md` and
`.agents/vendor/android-skills/security/android-permissions-security/SKILL.md` (Kotlin examples apply only
when we write native modules).

### CODE (MASVS-CODE-1 to MASVS-CODE-4)

- Release builds are not debuggable: no `android:debuggable="true"`, no development menu, no dev client
  entry, no test ad unit IDs, no sample IDs or empty privacy policy URL (the starter's release guard fails
  the build on these; keep it).
- `minSdk` and `targetSdk` meet the current Google Play requirement (see the `store-release` skill).
- SQL uses bound parameters (`?` placeholders), never string interpolation.
- Input from files, deep links, clipboard and network is validated for type, size and range before use.
- Dependencies (also see below): no known vulnerable versions (`pnpm audit`, read the advisories, do not
  auto-upgrade unrelated packages).

### RESILIENCE (MASVS-RESILIENCE-1 to MASVS-RESILIENCE-4)

- Usually out of scope for our apps. R8 minification for release is enough unless a product handles money or
  secrets that justify more. Do not add paid anti-tamper SDKs.

### PRIVACY (MASVS-PRIVACY-1 to MASVS-PRIVACY-4)

- List every SDK and what it collects by default. Ads (`react-native-google-mobile-ads`) collect device
  identifiers and need Google UMP consent for EEA and UK users before loading ads. Billing libraries send
  purchase data to Google Play. Analytics and crash reporting are not added unless the PRD and the Data
  safety form cover them.
- The privacy policy and the Google Play Data safety form match what the app and every SDK actually collect
  and share. A mismatch is a release blocker.
- Users can use the app without an account where the product allows it, and can delete their data.
- Do not collect advertising ID or location unless a feature needs it.

## Dependencies

For each new or upgraded package: Is it maintained (recent releases, open issues answered)? Does it run
install scripts (`preinstall`, `postinstall`)? Is it a single-maintainer package doing something
security-relevant? Does it pull in network, analytics or ads code? Is the version pinned and the lockfile
diff limited to it? Prefer fewer dependencies.

## Reporting findings

For each finding give: severity (Critical, High, Medium, Low), confidence (confirmed, likely, possible),
MASVS control ID, the file and line or manifest entry, the flow an attacker or a leak would follow, and the
fix. One finding per root cause; merge duplicates.

- Do not label a theoretical issue as exploitable without evidence. Mark it "possible" and say what would
  confirm it.
- Leave out generic items with no concrete impact in this app (generic denial of service, rate limiting on a
  server we do not have, "validate all input" without a specific sink).
- Sort by severity. Critical and High block release.

Sources: [OWASP MASVS](https://github.com/OWASP/masvs) and [MASTG](https://github.com/OWASP/mastg)
(CC-BY-SA-4.0, control IDs and links only, no text); [android/skills](https://github.com/android/skills)
`security/android-intent-security`, `security/android-permissions-security` (Apache-2.0, adapted, Copyright
Google LLC); [trailofbits/skills](https://github.com/trailofbits/skills) `supply-chain-risk-auditor`
(CC-BY-SA-4.0, ideas only, no text); Expo and Android documentation (facts); BT Labs
`.agents/BEST_PRACTICES.md`.
