# Best practices

Read before editing. Each entry is a rule learned from a real defect or owner correction. When you learn a new
reusable lesson, add it here in the same change: one short rule, the reason, and where it applies. Remove a rule
only when the code it describes no longer exists.

## Process

- Reproduce a reported bug with the owner's exact steps before changing code, and add a regression test that
  fails without the fix.
- Delete temporary verification scripts, specs and screenshot hooks before committing. Format only the files you
  changed.
- Adding a dependency must not re-resolve unrelated ones. Read the whole lockfile diff, keep only the new
  package's entries, and confirm with a frozen-lockfile install.
- A scheduled or long-running job logs "started" before it works, so a killed run is visible instead of
  silent.
- Never ask the owner to confirm something they cannot see. Show the exact artifact (build, listing text,
  post, document) before asking for approval.
