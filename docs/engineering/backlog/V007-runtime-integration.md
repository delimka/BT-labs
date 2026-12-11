---
id: V007
status: done
depends_on: [V006]
---
# V007: Adopt runtime verification in BT Labs

Owner: BT Labs. Starts after the runtime's V006 is validated and reviewed.

Work:
- Choose the reviewed runtime commit and update the snapshot and `agent-runtime.lock.json` with the sync command.
- Define the trusted checks for one approved studio task; keep studio requirements out of the generic runtime.
- Exercise a valid review request, failed check, stale fingerprint and owner-approval stop in the studio workflow.
- Record actual results, the adopted commit and any environment limits in Engineering status.

Done when the lock matches the adopted package and the studio cases have run with reviewed outcomes.
Do not edit runtime verification code in this repository. Fix it upstream and adopt another commit.

Status 2026-12-11: adopted runtime `b0298386d7d7cc4afb93ee31464ee1d19dab3b49` with the sync command after the
sync script learned the `verification` and `runtime_common` packages. The Deadline Calendar manifest
(template in [verification/](../verification/deadline-calendar.manifest.json)) passed the four studio cases;
results are in [Engineering status](../STATUS.md). Re-adopted on the TypeScript runtime `659094a` with the same
results. The owner accepted the outcomes on 2026-12-11.
