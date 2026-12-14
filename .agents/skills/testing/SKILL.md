---
name: testing
description: Use when writing, changing or running tests (unit, component, API integration, browser end-to-end, release build guards), when fixing a bug, or before reporting any task as done.
---

# Testing

A test exists to catch a specific break. A claim that something works needs a command you ran in this session
and its output.

## What to test at which level

| Code | Test | Notes |
|---|---|---|
| Pure logic: calculations, parsing, formatting, state transitions | Unit test (the repository's runner) | Most tests live here. |
| Payments, consent, sync, timers | Unit test of a framework-free controller against a mocked provider | See "Controllers" below. |
| Persistence and server endpoints | Integration tests against a real database of the same engine | Cover every schema migration, authorization and error responses. |
| Pages and components | Testing Library for the product's framework | Query like a user; see "Component tests". |
| Critical user journeys | Browser end-to-end tests run locally | Few flows, tagged `smoke`. |
| Release build guards (template values, missing configuration) | Run the guard against deliberately missing values | Fast, no full build where avoidable. |

Fixtures are deterministic and hand-checked. Do not pad fixtures with dummy data to make counts match.

## Red-green cycle (logic and bug fixes)

1. Write one small test for one behavior, named after that behavior.
2. Run it and watch it fail. It must fail for the expected reason (missing behavior), not because of a typo,
   import error or crash. A test that passes immediately tests existing behavior: fix the test.
3. Write the minimum code that makes it pass. No extra options or refactors.
4. Run the test and the project's full test suite. Fix the code, not the test.
5. Refactor only while green.

For a reported bug, first reproduce it with the reporter's exact steps, then write the failing test that
reproduces it. Exceptions (throwaway spikes, generated code, pure configuration) need a stated reason in the
handoff. Detail and examples: `.agents/vendor/superpowers/skills/test-driven-development/SKILL.md`.

## Writing tests that catch bugs

Before writing a test body, name the production change that would make it fail. If you cannot, test an
observable behavior instead.

- Derive expected values by hand. Use literals or hand-checked fixtures, never the code under test or its
  helpers to compute the expectation.
- Test behavior, not decisions: "a failed call is retried 3 times and never a 4th", not
  `expect(MAX_RETRIES).toBe(3)`. Do not assert exact copy unless the wording is the requirement.
- Test our boundary (the query we build, the payload we send, the state we expose), not the framework's
  internals.
- Mock only slow or external boundaries: the payment provider, email and other third-party APIs, the clock,
  the network. Keep
  the logic the test depends on real.
- Mock data mirrors the complete real structure, including fields the test does not read.
- Never assert on the mock itself (for example a `*-mock` test ID). Assert what the real code did with it.
- Give success, error, pending and malformed responses their own fixtures, so the wrong branch cannot pass.
- Cleanup used only by tests lives in test utilities, not as methods on production classes.
- Finish with a mutation check: for each realistic mutation (wrong constant, wrong branch, missing state
  change, empty return, missing validation of empty or malformed input) at least one test should fail.

Detail: `.agents/vendor/superpowers/skills/test-driven-development/writing-good-tests.md`.

## Controllers: keep provider logic out of UI components

Payment, consent and other third-party flows go in a framework-free controller (plain TypeScript) that takes
the provider client as an injected dependency. Test every outcome against a mocked provider:

- payments: paid, pending, pending then paid, user cancelled, unknown state, error, timeout;
- every outcome clears the busy state;
- a cached entitlement never overwrites a fresher provider answer;
- a slower, older query never undoes a newer result.

These cases come from real defects in an earlier BT Labs starter (see `.agents/BEST_PRACTICES.md`).

## Component tests (Testing Library)

Check the installed Testing Library package and version in `package.json` and read its documentation for
that version before using an API.

Rules:

- Query through `screen`, not through values destructured from `render()`.
- Query priority: `getByRole` (with `{ name }`) > `getByLabelText` > `getByPlaceholderText` > `getByText` >
  `getByDisplayValue` > `getByTestId` (last resort). A `getByRole` query also checks accessibility.
- Use `getBy*` when the element must exist, `queryBy*` only for `.not.toBeInTheDocument()`, and `findBy*` for
  elements that appear asynchronously (not `waitFor` around `getBy*`).
- Prefer `userEvent` (`const user = userEvent.setup(); await user.click(...)`) over `fireEvent`. Use
  `fireEvent` only for events `userEvent` does not support.
- Inside `waitFor`: one assertion, no side effects, never an empty callback.
- Do not wrap `render`, `fireEvent` or `userEvent` in `act()`; Testing Library does it. Call `cleanup()` only
  if the runner setup does not do it automatically.
- Use the jest-dom matchers (`toBeInTheDocument`, `toBeDisabled`, `toHaveTextContent`,
  `toHaveAccessibleName`) instead of reading attributes.
- Wrap providers with the `wrapper` render option in one shared test helper.

## Browser end-to-end tests (local only)

A browser test runner is a new tool in a project: justify it in the task and pin its version. Runs stay on the
local machine or the approved CI.

- Do not use paid cloud runners or AI-driven assertions that upload screenshots to an external model.
- Select elements by role and accessible name first, then by a stable test ID named by page and purpose
  (`settings-export-button`). Never select by position, generated class names or screen coordinates.
- Wait for conditions, not time: wait for an element, a URL or a network response. No fixed sleeps.
- Tag a few critical flows as `smoke` and run that subset on every change.
- Each flow starts from a known state (fresh browser context, seeded data) and does not depend on another
  flow having run.
- Run against a production build before a release, not only against the development server.

## Release build guards

A guard that fails the release build on missing configuration or template values is tested by running it
with the value deliberately missing.

- Simulate a missing value with an empty override on the command line or in the test's environment, without
  editing the real configuration file.
- If a settings file must be hidden, rename it, restore it in a `finally` block, and compare its hash after.
- Check every command that can produce a release artifact, not only the one you usually run.
- Never print secret values.

## Flaky tests

Replace sleeps with waiting for the actual condition (`findBy*`, `waitFor`, fake timers, the browser
runner's waits). A fixed delay is allowed only when the behavior under test is itself timing (debounce,
timeout), and then use fake timers. A test that fails intermittently is a bug to investigate with the
`debugging` skill, not to retry until green.

## Completion gate

Before saying "done", "fixed" or "passing":

1. Identify the command that proves the claim (tests, type check, lint, build, the browser flow).
2. Run it fresh, in full, in this session. A run from earlier, from another agent or from another tree does
   not count.
3. Read the whole output and the exit code. Count failures and warnings.
4. Only then state the result, with the evidence.

- Run the project's full test suite, not only the file you changed. Report every failure by name, including
  ones you did not cause.
- A regression test is proven only by: passes with the fix, fails with the fix reverted, passes again with the
  fix restored.
- A build that compiles is not a passing test. A passing linter is not a passing build.
- Delegated work: read the diff and rerun the proof yourself. An agent's "success" report is not evidence.
- Words like "should", "probably" or "seems to" mean not verified.
- Re-read the acceptance criteria and check each one; passing tests do not prove the requirements are met.

Detail: `.agents/vendor/superpowers/skills/verification-before-completion/SKILL.md`.

## Reporting

List the exact commands run and whether each passed (with counts). If the environment prevented a test, say
so explicitly and name what is unverified. Separate a working integration from a stub or a build-only result.

Sources: [obra/superpowers](https://github.com/obra/superpowers) test-driven-development,
writing-good-tests, verification-before-completion (MIT, adapted);
[Testing Library](https://testing-library.com/docs/) query priority and user-event guidance (facts); BT Labs
`.agents/BEST_PRACTICES.md`.
