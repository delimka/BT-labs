# Technology Stack

## Mobile apps (Stage 1)

| Layer | Choice | Notes |
|---|---|---|
| Framework | React Native + Expo | New Architecture; development builds, not Expo Go |
| Language | TypeScript (strict) | |
| Package manager | pnpm | `save-exact=true`; `npx expo install` for SDK packages; commit `pnpm-lock.yaml` |
| Navigation | Expo Router | |
| Local data | SQLite (`expo-sqlite`) | Offline first |
| Remote state | TanStack Query (only if the app uses the network) | |
| Ads | Google AdMob via `react-native-google-mobile-ads` | Config plugin; UMP consent for EEA/UK |
| In-app purchases | Google Play Billing via a free, open-source library | |
| Crash reports / analytics | Firebase (free tier) or Play Console vitals only | Disclose in Data safety form |
| E2E tests | Maestro | |
| Builds | Local: `expo prebuild` + `./gradlew bundleRelease` | EAS Build only within its free tier, if ever |
| Distribution | Google Play (AAB, Play App Signing) | iOS deferred |

Details for agents: `.agents/skills/mobile/SKILL.md`.

### Considered: NitroUI

NitroUI (Margelo, `create-nitro-ui`) replaces the React Native host and was 0.5.0 on 2026-12-09. Rejected for
app #1 because AdMob, Play Billing and other RN/Expo libraries do not carry over automatically. Revisit for a
later app once the SDK matures.

## Server-side and internal tooling (Stage 2+)

Same stack the Founder already uses in other projects. Only built when a product or the studio needs it.

| Layer | Choice |
|---|---|
| Web / dashboard | Next.js + TypeScript |
| API | NestJS |
| Database | PostgreSQL (with pgvector if agent memory needs it) |
| Queue / cache | Redis + BullMQ |
| Logging | Pino |
| Web E2E tests | Playwright |
| Containers | Docker |
| Hosting | Local PC first; existing Netcup VPS only after checking free capacity |
| CI/CD | GitHub Actions |
| Agent integrations | MCP servers (open source), Claude Code and Codex CLI in headless mode |

## Conventions

- One GitHub repository per product: `bt-<product-slug>`. This repository (`bt-labs`) holds the company OS only.
- Branches: `main` is always releasable. Work happens on `task/NNN-short-name` branches.
- Commit messages: imperative English, e.g. `Add shift export to CSV`. No AI attribution trailers.
- Application IDs: `ee.btlabs.<product>` — *to be confirmed once a domain is chosen*.
- Signing: the upload keystore lives outside every repository, with an offline backup. Losing it blocks updates
  until Google resets the upload key.
