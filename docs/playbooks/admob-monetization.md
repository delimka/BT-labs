# Monetization: AdMob and In-App Purchases

## Default model for Stage 1

**Free with ads + one-time "Pro" purchase that removes ads and unlocks extra features.**

Why: ads alone earn meaningful money only with thousands of daily active users. A one-time Pro unlock monetizes
the smaller group of engaged users from day one. A subscription is used only when the app delivers ongoing value
(sync, new content, recurring use).

## Ad formats

| Format | Revenue | User impact | Use |
|---|---|---|---|
| Banner | Lowest | Low | Optional, only on non-critical screens |
| Interstitial (full screen) | Medium | High | At natural breaks only, frequency-capped |
| Rewarded | Highest | Low (user chooses) | Unlock a feature or export temporarily |
| App open | Medium | Medium | Avoid in Stage 1 |

Never show an ad during a core task, right after app launch, or in a way that causes accidental clicks.
Google will limit or disable ad serving for policy violations.

## Setup (Founder)

1. Create an AdMob account with the studio Google account, linked to the OÜ.
2. Register the app in AdMob and create ad units. Ad unit IDs are not secrets but stay in config, not hard-coded.
3. Publish `app-ads.txt` on the developer website listed in Google Play.
4. Configure GDPR messages (Privacy & messaging) for EEA and UK users. This is mandatory for us in the EU.
5. Add payment details. AdMob pays out once earnings reach the payment threshold.

## Implementation (Developer)

- Library: `react-native-google-mobile-ads` with its Expo config plugin (requires a development build).
- Use Google test ad unit IDs in development. Never click your own live ads.
- Request consent through Google UMP before loading ads. Respect the result.
- Hide all ads immediately after a Pro purchase, including after reinstall (restore purchases).

## Revenue expectations

Treat ad revenue as a bonus, not a business plan, until we have real data. Track per product:
daily active users, impressions per user, eCPM, Pro conversion rate, revenue per user.
Use these numbers to decide whether a product is worth more investment.
