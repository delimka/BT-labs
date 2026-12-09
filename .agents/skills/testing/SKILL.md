---
name: testing
description: Use when writing, changing or running tests, or before reporting any task as done.
---

# Testing

## Expectations

- Pure logic (calculations, parsing, formatting, state transitions) → unit tests.
- Local persistence → tests against a real database file, including app restart and schema migration.
- Critical user journeys → end-to-end tests on Android (emulator or device).
- Backend services, when they exist → integration tests with real PostgreSQL and Redis.

Do not over-mock the code under test. Prefer deterministic fixtures. Fixtures must not be padded with dummy
data to make counts match.

## Reporting

Before saying done, list the exact commands run and whether each passed. If the environment prevented a test,
say so explicitly. A build that compiles is not a passing test.
