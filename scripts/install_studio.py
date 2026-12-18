"""Install the studio's skills, roles and agent runtime into a project, or update an earlier install.

    python <BT-labs>/scripts/install_studio.py <project>            # first install
    python <BT-labs>/scripts/install_studio.py <project> --update   # move to a newer studio commit

Files come from a committed revision of this repository (default HEAD), never from the working tree, so an
install is reproducible and never carries uncommitted or private files. `studio.lock.json` in the project
records the commit and a digest of every installed file.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def env_seconds(name, default):
    value = os.environ.get(name, "").strip()
    if not value:
        return default
    try:
        seconds = float(value)
    except ValueError:
        seconds = 0
    if seconds <= 0:
        raise SystemExit("install_studio: " + name + " must be a positive number of seconds")
    return seconds


# Settings: the defaults are listed in README.md ("Use the skills in a new project"); environment variables
# override them.
GIT_TIMEOUT_SECONDS = env_seconds("BT_INSTALL_GIT_TIMEOUT", 60)
INIT_TIMEOUT_SECONDS = env_seconds("BT_INSTALL_INIT_TIMEOUT", 60)

# Format contract with earlier installs; changing these breaks --update of existing projects.
LOCK_NAME = "studio.lock.json"
SCHEMA_VERSION = 1

# What a project receives, by source path. Everything else (products/, docs/, ideas/, approvals/, the other
# scripts, the studio's own AGENTS.md) stays in the studio. The legal, finance and sales skills run
# scripts/law_cache.py with its source list, so both are installed with them.
INCLUDED_PREFIXES = (".agents/skills/", ".agents/vendor/", ".claude/agents/")
INCLUDED_FILES = (".agents/BEST_PRACTICES.md", ".agents/THIRD_PARTY_NOTICES.md", "scripts/law_cache.py",
                  "scripts/legal-sources.json")
LAW_CACHE = "scripts/law_cache.py"
# law_cache.py stores fetched legal texts under <project>/knowledge/ (its DEFAULT_CACHE); never commit them.
LAW_CACHE_IGNORE = "/knowledge/"
# Never installed, even if committed under an included folder.
PRIVATE_PARTS = {"products", "docs", "ideas", "approvals", ".agent-runs"}
SKILLS = ".agents/skills/"
# Claude Code loads project skills from here; Codex reads .agents/skills/ directly.
CLAUDE_SKILLS = ".claude/skills/"
RUNTIME_ENTRY = ".agents/skills/agent-handoff/src/run-task.ts"

AGENTS_TEMPLATE = """# Agent rules

This project follows the BT Labs studio rules, installed by `install_studio.py` from studio commit
`{commit}` (see `studio.lock.json`; update with `--update`). Keep project-specific rules in this file.

## Rules

1. No paid services, paid APIs, paid libraries or metered AI calls without the owner's approval.
2. Stop and ask the owner before releasing, publishing, spending money, or anything irreversible or outward-facing.
3. State lives in files: every task leaves a handoff (done, next step, how to verify) so another agent or
   provider can continue. Commit each working step on the task branch.
4. Write code, comments, documentation and reports in English.
5. Never commit secrets.
6. Never claim tests passed unless they were run.
7. No dependency without a reason existing code is insufficient; pin exact versions.
8. External calls need timeouts and explicit error handling.
9. User-facing text must serve a real user need: no filler, placeholders or invented facts.
10. Plans, task files, handoffs, decisions and approvals are private: never commit them to a public repository.

## Before editing

Read `.agents/BEST_PRACTICES.md`. Read only the skills the task needs:

{skills}

Vendored reference skills are in `.agents/vendor/` (read `.agents/vendor/README.md` first). Role definitions
are in `.claude/agents/`; Claude Code runs them as subagents, Codex reads the role file as instructions.

## Shared handoff and runs

`docs/HANDOFF.md` is the shared handoff (Git-ignored). Run an approved task file with Claude or Codex:

    node {runtime} --task <task.md> --start claude
"""

CLAUDE_TEMPLATE = """@AGENTS.md

## Claude Code

- Delegate role work to the subagents in `.claude/agents/`.
- Before ending a session, update the handoff of every task you touched.
"""


class InstallError(Exception):
    pass


def git(source, *args):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0")
    try:
        result = subprocess.run(["git", "-C", str(source), *args], capture_output=True,
                                timeout=GIT_TIMEOUT_SECONDS, check=False, env=env)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise InstallError("git could not complete (unavailable or timed out)") from exc
    if result.returncode:
        raise InstallError("git " + args[0] + " failed in " + str(source))
    return result.stdout


def text_bytes(data):
    """Text files are compared and written with LF endings, so a checkout's line endings never look like an edit."""
    try:
        return data.decode("utf-8").replace("\r\n", "\n").encode("utf-8")
    except UnicodeDecodeError:
        return data


def digest(data):
    return hashlib.sha256(text_bytes(data)).hexdigest()


def safe_name(name):
    parts = PurePosixPath(name).parts
    return (name == PurePosixPath(name).as_posix() and "\\" not in name and not name.startswith("/")
            and all(part not in ("", ".", "..") and not re.search(r'[\x00-\x1f<>:"|?*]', part) for part in parts))


def included(name):
    if not (name.startswith(INCLUDED_PREFIXES) or name in INCLUDED_FILES):
        return False
    return not PRIVATE_PARTS.intersection(PurePosixPath(name).parts)


def installable(name):
    """A path an install can own: a studio file or its .claude/skills/ copy. --update removes nothing else."""
    if name.startswith(CLAUDE_SKILLS):
        name = SKILLS + name[len(CLAUDE_SKILLS):]
    return safe_name(name) and included(name)


def read_source(source, commit):
    """{target path: bytes} for the studio files at `commit`, including the .claude/skills/ copies."""
    resolved = git(source, "rev-parse", "--verify", commit + "^{commit}").decode().strip()
    files = {}
    for record in git(source, "ls-tree", "-r", "-z", "--full-tree", resolved).split(b"\0"):
        if not record:
            continue
        info, raw_name = record.split(b"\t", 1)
        mode, kind, oid = info.decode("ascii").split()
        name = raw_name.decode("utf-8")
        if not included(name):
            continue
        if kind != "blob" or mode not in ("100644", "100755") or not safe_name(name):
            raise InstallError("unsupported entry in the studio tree: " + name)
        data = text_bytes(git(source, "cat-file", "blob", oid))
        files[name] = data
        if name.startswith(SKILLS):
            files[CLAUDE_SKILLS + name[len(SKILLS):]] = data
    if not any(name.startswith(SKILLS) for name in files):
        raise InstallError("the studio commit has no skills under " + SKILLS)
    return resolved, files


def skill_lines(files):
    lines = []
    for name in sorted(files):
        path = PurePosixPath(name)
        if name.startswith(SKILLS) and path.name == "SKILL.md" and len(path.parts) == 4:
            text = files[name].decode("utf-8", "replace")
            found = re.search(r"^description:\s*(.+)$", text, re.MULTILINE)
            description = found.group(1).strip().strip('"') if found else ""
            lines.append("- `" + name + "`" + (": " + description if description else ""))
    return "\n".join(lines)


def read_lock(target):
    path = target / LOCK_NAME
    if not path.exists():
        return None
    try:
        lock = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise InstallError(LOCK_NAME + " cannot be read; fix or remove it") from exc
    if (not isinstance(lock, dict) or lock.get("schema_version") != SCHEMA_VERSION
            or not isinstance(lock.get("files"), dict)
            or not all(isinstance(name, str) and installable(name) for name in lock["files"])):
        raise InstallError(LOCK_NAME + " has an unknown format")
    return lock


def current_digest(target, name):
    path = target.joinpath(*PurePosixPath(name).parts)
    if not os.path.lexists(path):
        return None
    if path.is_symlink() or not path.is_file():
        raise InstallError("not a regular file, move it out of the way first: " + name)
    return digest(path.read_bytes())


def plan(target, files, lock):
    """Writes, removals and conflicts (files changed in the project, or not installed by us but in the way)."""
    installed = lock["files"] if lock else {}
    writes, removals, conflicts = [], [], []
    for name, data in sorted(files.items()):
        have = current_digest(target, name)
        if have == digest(data):
            continue
        if have is not None and installed.get(name) != have:
            conflicts.append(name)
        writes.append(name)
    for name in sorted(set(installed) - set(files)):
        have = current_digest(target, name)
        if have is None:
            continue
        if have != installed[name]:
            conflicts.append(name)
        removals.append(name)
    return writes, removals, conflicts


def write_file(target, name, data):
    path = target.joinpath(*PurePosixPath(name).parts)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".installing")
    try:
        temporary.write_bytes(data)
        os.replace(temporary, path)
    finally:
        if os.path.lexists(temporary):
            temporary.unlink()


def remove_file(target, name):
    path = target.joinpath(*PurePosixPath(name).parts)
    path.unlink()
    parent = path.parent
    while parent != target and parent.is_dir() and not any(parent.iterdir()):
        parent.rmdir()
        parent = parent.parent


def ignore_law_cache(target, out):
    """Adds the law cache folder to the project's .gitignore unless a line already names it."""
    path = target / ".gitignore"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    names = {line.strip() for line in text.splitlines()}
    if names & {LAW_CACHE_IGNORE, LAW_CACHE_IGNORE.lstrip("/"), LAW_CACHE_IGNORE.rstrip("/"),
                LAW_CACHE_IGNORE.strip("/")}:
        return
    if text and not text.endswith("\n"):
        text += "\n"
    text += "# Cached copies of official legal texts (" + LAW_CACHE + ")\n" + LAW_CACHE_IGNORE + "\n"
    write_file(target, ".gitignore", text.encode("utf-8"))
    out("Added " + LAW_CACHE_IGNORE + " to .gitignore (law cache).")


def init_runtime(target, out):
    """The runtime's --init: creates docs/HANDOFF.md and Git-ignores it and the run logs."""
    if not (target / ".git").exists():
        out("Not a Git repository: skipped the runtime setup. Run later: node " + RUNTIME_ENTRY + " --init")
        return
    node = shutil.which("node")
    if node is None:
        out("Node.js not found: skipped the runtime setup. Run later: node " + RUNTIME_ENTRY + " --init")
        return
    try:
        result = subprocess.run([node, str(target / RUNTIME_ENTRY), "--init", "--workspace", str(target)],
                                capture_output=True, text=True, timeout=INIT_TIMEOUT_SECONDS, check=False)
    except subprocess.TimeoutExpired:
        out("The runtime setup timed out. Run it again: node " + RUNTIME_ENTRY + " --init")
        return
    message = (result.stdout + result.stderr).strip().splitlines()
    out(("Runtime setup: " if result.returncode == 0 else "Runtime setup failed: ") + (message[-1] if message else ""))


def install(target, source=ROOT, commit="HEAD", update=False, force=False, init=True, out=print):
    target = Path(target).resolve()
    source = Path(source).resolve()
    if not target.is_dir():
        raise InstallError("target must be an existing folder: " + str(target))
    if target == source or source in target.parents:
        raise InstallError("install into a project folder, not into the studio repository")
    lock = read_lock(target)
    if lock and not update:
        raise InstallError("already installed from studio commit " + str(lock.get("commit")) + "; use --update")
    if update and not lock:
        raise InstallError("nothing to update: " + LOCK_NAME + " is missing; install first")
    resolved, files = read_source(source, commit)
    installed_before = lock["files"] if lock else {}
    writes, removals, conflicts = plan(target, files, lock)
    if conflicts and not force:
        raise InstallError("these files were changed in the project or are in the way; review them, then rerun "
                           "with --force to replace them:\n  " + "\n  ".join(conflicts))
    for name in writes:
        write_file(target, name, files[name])
    for name in removals:
        remove_file(target, name)
    created = []
    for name, text in (("AGENTS.md", AGENTS_TEMPLATE.format(commit=resolved[:12], skills=skill_lines(files),
                                                            runtime=RUNTIME_ENTRY)),
                       ("CLAUDE.md", CLAUDE_TEMPLATE)):
        if not (target / name).exists():
            write_file(target, name, text.encode("utf-8"))
            created.append(name)
    lock = {"schema_version": SCHEMA_VERSION, "source": "BT-labs", "commit": resolved,
            "files": {name: digest(data) for name, data in sorted(files.items())}}
    write_file(target, LOCK_NAME, (json.dumps(lock, indent=2) + "\n").encode("utf-8"))
    out("Studio commit " + resolved[:12] + ": " + str(len(writes)) + " files written, " + str(len(removals))
        + " removed, " + str(len(files) - len(writes)) + " unchanged.")
    if created:
        out("Created " + " and ".join(created) + "; they belong to the project and are never updated.")
    # Only when the law cache first arrives, so a project that later drops the ignore line keeps its choice.
    if LAW_CACHE in files and LAW_CACHE not in installed_before:
        ignore_law_cache(target, out)
    if init and RUNTIME_ENTRY in files:
        init_runtime(target, out)
    return writes, removals


def main(argv=None):
    parser = argparse.ArgumentParser(description="Install the studio's skills, roles and runtime into a project.")
    parser.add_argument("target", help="the project folder")
    parser.add_argument("--update", action="store_true", help="move an existing install to the studio commit")
    parser.add_argument("--commit", default="HEAD", help="studio commit to install (default HEAD)")
    parser.add_argument("--force", action="store_true", help="replace files changed in the project")
    parser.add_argument("--no-init", dest="init", action="store_false", help="skip the runtime's --init")
    parser.add_argument("--source", default=str(ROOT), help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    try:
        install(args.target, Path(args.source), args.commit, args.update, args.force, args.init)
    except InstallError as exc:
        print("install_studio: " + str(exc), file=sys.stderr)
        return 1
    except OSError as exc:
        # Files written before the error match the studio commit, so a rerun after fixing the cause skips them.
        print("install_studio: file system error; " + LOCK_NAME + " was not changed: " + str(exc),
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
