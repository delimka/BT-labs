---
name: testing
description: Use when writing, changing or running tests (unit, React Native component, Maestro end-to-end, Gradle build guards), when fixing a bug, or before reporting any task as done.
---

# Testing

A test exists to catch a specific break. A claim that something works needs a command you ran in this session
and its output.

## What to test at which level

| Code | Test | Notes |
|---|---|---|
| Pure logic: calculations, parsing, formatting, state transitions | Unit test (Jest) | Most tests live here. |
| Purchases, ads consent, sync, timers | Unit test of a React-free controller against a mocked store or SDK | See "Controllers" below. |
| Local persistence | Tests against a real database file | Cover app restart and every schema migration. |
| Screens and components | React Native Testing Library (RNTL) | Query like a user; see "Component tests". |
| Critical user journeys | Maestro on a local Android emulator or device | Few flows, tagged `smoke`. |
| Gradle build guards (signing, template values) | `gradlew --dry-run` | Seconds, no compilation. |
| Backend services, when they exist | Integration tests with real PostgreSQL and Redis | |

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
- Mock only slow or external boundaries: the Play Billing client, the ads SDK, the clock, the network. Keep
  the logic the test depends on real.
- Mock data mirrors the complete real structure, including fields the test does not read.
- Never assert on the mock itself (for example a `*-mock` test ID). Assert what the real code did with it.
- Give success, error, pending and malformed responses their own fixtures, so the wrong branch cannot pass.
- Cleanup used only by tests lives in test utilities, not as methods on production classes.
- Finish with a mutation check: for each realistic mutation (wrong constant, wrong branch, missing state
  change, empty return, missing validation of empty or malformed input) at least one test should fail.

Detail: `.agents/vendor/superpowers/skills/test-driven-development/writing-good-tests.md`.

## Controllers: keep SDK logic out of React

Purchase, consent and other SDK flows go in a React-free controller (plain TypeScript) that takes the store or
SDK as an injected dependency. Test every outcome against a mocked store:

- billing: purchased, pending, pending then purchased, user cancelled, unknown state, error, timeout,
  restore after reinstall;
- every outcome clears the busy state;
- a cached entitlement never overwrites a fresher store answer;
- a slower, older query never undoes a newer result.

These cases come from real defects in the BT Labs Expo starter (see `.agents/BEST_PRACTICES.md`).

## Component tests (React Native Testing Library)

Check the installed version first: read `@testing-library/react-native` in `package.json`.

- v14 (React 19+): `render`, `fireEvent`, `rerender`, `act` and `renderHook` are async. `await` them.
  Read `.agents/vendor/rn-testing-library/skills/react-native-testing/references/api-reference-v14.md`.
- v13: `render` is synchronous. Read `.../references/api-reference-v13.md`.

Rules:

- Query through `screen`, not through values destructured from `render()`.
- Query priority: `getByRole` (with `{ name }`) > `getByLabelText` > `getByPlaceholderText` > `getByText` >
  `getByDisplayValue` > `getByTestId` (last resort). A `getByRole` query also checks accessibility.
- Use `getBy*` when the element must exist, `queryBy*` only for `.not.toBeOnTheScreen()`, and `findBy*` for
  elements that appear asynchronously (not `waitFor` around `getBy*`).
- Prefer `userEvent` (`const user = userEvent.setup(); await user.press(...)`) over `fireEvent`. Use
  `fireEvent` only for events `userEvent` does not support.
- Inside `waitFor`: one assertion, no side effects, never an empty callback.
- Do not wrap `render`, `fireEvent` or `userEvent` in `act()`, and do not call `cleanup()`; both are
  automatic.
- Use RNTL matchers (`toBeOnTheScreen`, `toBeDisabled`, `toHaveTextContent`, `toHaveAccessibleName`) instead
  of reading props.
- Wrap providers with the `wrapper` render option in one shared test helper.

Anti-pattern list: `.agents/vendor/rn-testing-library/skills/react-native-testing/references/anti-patterns.md`.

## End-to-end tests with Maestro (local only)

Maestro is a new tool in a project: justify it in the task and record the pinned CLI version in the app's
README. Runs stay on a local emulator or a connected device.

- Do not use Maestro Cloud, its CI integrations, or the AI commands (`assertWithAI`,
  `assertNoDefectsWithAI`, `extractTextWithAI`). The AI commands upload screenshots to an external model.
- Select elements by `id`: Maestro maps a React Native `testID` to `id`. Name test IDs by screen and purpose
  (`settings-export-button`), keep them stable, and never select by `index` or screen coordinates. Visible
  text selectors are acceptable for fixed, non-translated labels.
- Wait for conditions, not time: use `extendedWaitUntil` with `visible` and a `timeout` in milliseconds for
  slow screens, and `waitForAnimationToEnd` after transitions. No fixed sleeps.
- Tag flows in the flow header (`tags: [smoke]`) and run subsets with `maestro test <dir> --include-tags=smoke`.
- Each flow starts from a known state (`launchApp` with cleared state, or seeded data) and does not depend on
  another flow having run.
- Run against a release-like build before a release, not only against a development build.

Reference: https://docs.maestro.dev/llms.txt (selectors, wait commands, test discovery and tags).

## Gradle build guards

Test guards that run in `gradle.taskGraph.whenReady` (missing release signing, template values left in) with
`gradlew --dry-run <task>`: it fails in seconds without compiling.

- Simulate a missing property with an empty command-line value (`-PSOME_PROPERTY=`), which overrides
  `gradle.properties` without editing it.
- If a settings file must be hidden, rename it, restore it in a `finally` block, and compare its hash after.
- Check every task that can produce a release artifact (for example `bundleRelease`, `assembleRelease`,
  `signReleaseBundle`, `packageReleaseBundle`), not only the one you usually run.
- Never print signing values.

## Flaky tests

Replace sleeps with waiting for the actual condition (`findBy*`, `waitFor`, Jest fake timers,
`extendedWaitUntil`). A fixed delay is allowed only when the behavior under test is itself timing (debounce,
timeout), and then use fake timers. A test that fails intermittently is a bug to investigate with the
`debugging` skill, not to retry until green.

## Completion gate

Before saying "done", "fixed" or "passing":

1. Identify the command that proves the claim (tests, type check, lint, build, the device flow).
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
[callstack/react-native-testing-library](https://github.com/callstack/react-native-testing-library)
`skills/react-native-testing` (MIT, adapted); Maestro rules written from
[docs.maestro.dev](https://docs.maestro.dev/llms.txt) (facts only); BT Labs `.agents/BEST_PRACTICES.md`.
