# BT Labs roadmap

BT Labs builds apps. [BT-agent-runtime](https://github.com/delimka/BT-agent-runtime) owns the reusable
task engine. Runtime code changes start there; this repository adopts a reviewed, pinned version.

Phase 0 is complete: the runtime is modular and both repositories share the same package.
Phase 1 is implemented upstream and adopted here at runtime `b029838`; the studio cases ran on 2026-12-11
and await owner review ([Engineering status](docs/engineering/STATUS.md)).

## Verification (phase 1, done)

[V001-V006](https://github.com/delimka/BT-agent-runtime/blob/main/ROADMAP.md) are implemented in the runtime
repository. [V007: studio integration](docs/engineering/backlog/V007-runtime-integration.md) adopted that
version and exercised it on Deadline Calendar; the owner accepted the results on 2026-12-11.

| Work | Runtime owner | BT Labs work | Status |
|---|---|---|---|
| 1. Verification | Manifest, executor, fingerprint, evidence and runner gate | V007: adopt the reviewed version and validate a studio task | Done (owner accepted 2026-12-11) |
| 2. Recovery | Handoff validation and action identity | Define which studio actions may resume | Planned |
| 3. Role workflow | Bounded step execution and generic transitions | Developer/QA roles, review rules and repair limits | Planned |
| 4. Measurement | Trace format and evaluation support | Real app-task cases, baselines and adoption evidence | Planned |
| 5. MCP | Server over the runtime task engine | Client setup, project tools and access policy | Planned |

## Studio role workflow

The intended sequence is Developer -> required checks -> independent QA -> bounded repairs -> owner
review where needed. BT Labs defines role prompts, acceptance criteria, repair limits and approval policy.
The runtime supplies execution mechanisms; it does not decide the studio's business policy.

Start with one approved task and sequential sessions. Any parallel work needs disjoint ownership and the
existing concurrency limit. Repeated failures stop with evidence for a human.

For each completed step, record the implementation commit, checks actually run and one failure/fix case
in [Engineering status](docs/engineering/STATUS.md). Historical test results do not validate new behavior.

App delivery remains the main use case. No extra hosted platform or paid API is part of this plan.
