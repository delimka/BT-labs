---
name: performance
description: Use when a web page loads slowly, responds late to input, shifts its layout, grows in memory, ships a large JavaScript bundle, when a server endpoint or query is slow, before adding a heavy client-side dependency, or when reviewing code for performance. Measure first, then change one thing and re-measure.
---

# Performance

## Rule: measure first

No optimization without a number. A change that does not improve a measured metric is reverted.

1. **Baseline.** Pick one metric for the reported problem (table below) and measure it 5 times; record the
   median, browser and version, device or throttling profile, build type and commit.
2. **Change one thing**, chosen from the evidence (profiler trace, bundle report, query plan), not from a
   general list.
3. **Re-measure** the same way with the same profile and build type.
4. **Keep or revert.** Report before and after, for example "LCP 3.1 s to 2.2 s (median of 5, production
   build, Lighthouse mobile profile, commit abc123)".

Measure production builds: development servers serve unminified code with debug checks and are not
representative. Test with network and CPU throttling as well as unthrottled; not every user has a fast device
or connection.

Do not suggest memoization, state-library changes or rewrites without a measured render or interaction
problem. Check the installed framework and library version before suggesting an API-specific fix.

## Measure

Use [Core Web Vitals](https://web.dev/articles/vitals) (LCP, INP, CLS) as the page-level metrics. Read the
current thresholds on that page rather than quoting them from memory.

| Problem | Metric | How (no new dependency) |
|---|---|---|
| Slow page load | LCP, time to first byte | Lighthouse in Chrome DevTools on the production build, mobile profile |
| Late response to input | INP, long tasks | DevTools Performance panel, record only the interaction |
| Layout jumps | CLS | Lighthouse, or the Performance panel's layout shift track |
| Slow re-renders | Commit durations, re-render counts | The framework's own developer tools profiler |
| Memory growth | JS heap over repeated actions | DevTools Memory panel: heap snapshot before and after repeating the flow 10 times |
| Large JS bundle | Bundle and chunk sizes, largest modules | The build tool's own size output or bundle analyzer, if the repository has one |
| Slow endpoint | Server response time, query time | Server timing logs; the database's `EXPLAIN` for the slow query |

Write the largest modules, bundle sizes and metric values in the report as text, so the next agent can
compare.

## Fixes by evidence

Apply a fix only when the measurement points to it.

**Loading**

- Render the main content on the server or statically where the framework supports it; do not block first
  paint on client-side data fetching that could happen on the server.
- Load only what the first view needs; split code by route and lazy-load heavy, rarely used components.
- Import functions directly instead of through barrels that re-export a whole library.
- Fonts: as few families and weights as the design needs, self-hosted or with a fallback that limits layout
  shift.
- Third-party scripts load after the main content and only after consent where consent is required.

**Images**

- Serve images at the size they are displayed, in a modern format where supported, with `width` and `height`
  (or an aspect ratio) set to prevent layout shift. Lazy-load images below the first view; never the main
  image of the first view.

**Interaction**

- Profile first. If a context or store update re-renders large subtrees, split the state or move it closer to
  where it is used before reaching for a new state library.
- Break long synchronous work into smaller chunks or move it off the main thread; defer non-urgent updates.
- Long or unbounded lists are paginated or virtualised; a virtualisation library is a new dependency
  (AGENTS.md rule 9) and needs a measurement that shows the plain list is the bottleneck.

**Bundle size**

- Before adding a client-side dependency, compare bundle size with and without it; record both in the task
  handoff.
- Prefer platform APIs (`Intl`, `fetch`, `URL`, date formatting) over libraries that duplicate them.

**Server and database**

- Index the columns used in `WHERE`, `JOIN` and `ORDER BY` of hot queries; read pages, not whole tables.
- Remove N+1 query patterns; fetch related data in one query or a batched call.
- Cache only with an explicit invalidation rule.

**Memory**

- Every subscription, listener, timer and interval started in an effect or component is cleaned up when it
  unmounts.
- Do not keep growing arrays or caches in module scope.

## After release

Watch production error and performance data the product already collects (server logs, field Core Web
Vitals if the PRD approves collecting them). A regression gets a task with the metric and the affected
version.

Sources: [web.dev Core Web Vitals](https://web.dev/articles/vitals) (metric names);
[Chrome DevTools documentation](https://developer.chrome.com/docs/devtools) (tools). Written in our own
words.
