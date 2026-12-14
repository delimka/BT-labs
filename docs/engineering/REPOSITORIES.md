# Repository ownership

| Area | BT-agent-runtime | BT Labs |
|---|---|---|
| Purpose | Reusable local agent runtime | Studio operating system for web products and business work |
| Providers, quotas, processes, state | Owns the implementation | Uses the pinned package |
| Verification and recovery | Owns future implementation | Defines project checks and adoption |
| Roles | Generic execution mechanisms | Developer, QA, design and business policy |
| Skills | Handoff and task execution | Testing, design, security and other studio skills |
| Products | No product-specific code | Product work and product repositories |
| MCP | Future server | Client and project integration |

## One source of runtime code

[BT-agent-runtime](https://github.com/delimka/BT-agent-runtime) is the source. Do not edit the studio copy
under `.agents/skills/agent-handoff` independently. Its installed skill name stays `agent-handoff` and its
Python package stays `agent_handoff`; the repository rename does not change those interfaces.

[agent-runtime.lock.json](../../agent-runtime.lock.json) records the source commit and hashes of the
managed package files. The [sync command](../../scripts/sync_agent_runtime.py) reads committed source
blobs and refuses dirty source or locally modified managed files. It does not fetch or run tests.

## Updating the studio

1. Make and review the runtime change in its repository. Record the checks actually run there.
2. Select the full commit hash, then run:

   ```sh
   python -B scripts/sync_agent_runtime.py --source /path/to/BT-agent-runtime --update --ref FULL_COMMIT_SHA
   python -B scripts/sync_agent_runtime.py --source /path/to/BT-agent-runtime --check
   ```

3. Review the snapshot and lock diff. Run the required studio integration checks before claiming the
   adopted behavior is validated. [V007](backlog/V007-runtime-integration.md) covers verification adoption.
4. Commit the snapshot and lock together.

The sync includes only public package files. Repository metadata, local settings, raw logs and live task
state stay outside the snapshot. An interrupted update can leave partial files; the old lock remains so
the mismatch is detectable. Inspect the diff before retrying instead of discarding work.
