---
name: store-release
description: Use when preparing an Android release, a Google Play store listing, or a release approval request.
---

# Store release

Google Play policies and console requirements change. Check the current Play Console Help pages instead of
relying on memory.

## Build

- Increment the version name and version code.
- Release artifact is an Android App Bundle (`.aab`) signed with the upload key; Play App Signing holds the app
  signing key.
- Target API level meets Google Play's current requirement.
- No debug flags, development menus or test ad unit IDs in the release build.
- The app works offline on a clean install, and data survives restart and update.

## Listing and compliance

- Title, short and full descriptions, icon, feature graphic and phone screenshots are final and match the app.
- A privacy policy URL is live and accurate.
- The Data safety form matches what the app and every SDK actually collect.
- Content rating, target audience, and ads declaration are complete.
- EEA and UK users see a consent prompt before personalized ads.

## Rollout

Upload to internal testing first and install from Google Play. Then request owner approval with the completed
checklist, and roll out to production in stages.
