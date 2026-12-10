# Google Play Release Checklist

QA completes this checklist and attaches it to the G3 release approval request. Any unchecked item blocks the release.

## Build

- [ ] Version name and version code incremented
- [ ] Release build is an Android App Bundle (`.aab`) signed with the upload key
- [ ] Target API level meets Google Play's current requirement
- [ ] No debug flags, test ad unit IDs in production, or development menus
- [ ] Only the permissions the app actually uses are declared
- [ ] App starts and works offline on a clean install
- [ ] Data survives app restart and app update

## Quality

- [ ] All tasks in the release are `done` with QA reports
- [ ] Unit tests and Maestro flows pass on the release build
- [ ] Tested on at least one physical Android device and one small-screen emulator
- [ ] No crash in a 15-minute exploratory session
- [ ] Structure audit, read-only, without adding dependencies: `npx --yes knip@6.55.0 --no-progress` (unused files,
      exports, dependencies) and `npx --yes jscpd@5.4.3 src --min-tokens 50 --reporters console` (copy-paste).
      Each finding is fixed or recorded with a reason. Bump the pinned versions deliberately.

## Store listing

- [ ] App name, short description and full description final (see `marketing/store-listing.md`)
- [ ] App icon 512×512, feature graphic 1024×500
- [ ] At least 4 phone screenshots
- [ ] Category and contact details set
- [ ] Privacy policy URL live and accurate

## Policy and compliance

- [ ] Data safety form matches what the app and its SDKs (AdMob, Firebase) actually collect
- [ ] Content rating questionnaire completed
- [ ] Target audience and content set (not aimed at children unless planned for)
- [ ] Ads declaration set correctly
- [ ] GDPR consent (Google UMP) shown to EEA/UK users before personalized ads
- [ ] `app-ads.txt` published on the developer website (if ads are used)

## Rollout

- [ ] Uploaded to internal testing first and installed from Google Play
- [ ] Production rollout plan written (start with a staged rollout percentage)
- [ ] Release notes written in all listing languages
