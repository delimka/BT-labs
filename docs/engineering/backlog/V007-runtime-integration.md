---
id: V007
status: planned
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
