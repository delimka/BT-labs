# Technology Stack

Products are web applications. This is the default stack the Founder already uses in other projects; a product
may deviate when its task file records the reason.

## Web applications

| Layer | Choice | Notes |
|---|---|---|
| Language | TypeScript (strict) | |
| Package manager | pnpm | `save-exact=true`; commit `pnpm-lock.yaml` |
| Web app / dashboard | Next.js | |
| Content sites | React + Vite with prerendered pages | When there is no server-side logic |
| API | NestJS | Only when the product needs a backend |
| Database | PostgreSQL (with pgvector if agent memory needs it) | |
| Queue / cache | Redis + BullMQ | Only when needed |
| Logging | Pino | |
| Unit and component tests | The test runner already in the product repository | |
| E2E tests | Playwright | |
| Containers | Docker | |
| Hosting | Local PC first; existing Netcup VPS only after checking free capacity | No new paid hosting without approval |
| CI/CD | GitHub Actions | |
| Agent integrations | MCP servers (open source), Claude Code and Codex CLI in headless mode | |

No paid SaaS, paid APIs or analytics SDKs without owner approval (AGENTS.md rule 1).

## Conventions

- One GitHub repository per product: `bt-<product-slug>`. This repository (`bt-labs`) holds the company OS only.
- Branches: `main` is always releasable. Work happens on `task/NNN-short-name` branches.
- Commit messages: imperative English, e.g. `Add shift export to CSV`. No AI attribution trailers.
- Secrets (`.env` files, API keys, deployment credentials) live outside every repository.
