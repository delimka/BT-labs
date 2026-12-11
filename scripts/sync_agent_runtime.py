"""Adopt a reviewed runtime commit, or check the studio's pinned snapshot."""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / ".agents/skills/agent-handoff"
LOCK = ROOT / "agent-runtime.lock.json"
REPOSITORY = "https://github.com/delimka/BT-agent-runtime"
# The TypeScript runtime (Node.js 22.18+ runs src/ directly) and its fake-CLI test suite.
PACKAGES = ("src", "test")
FIXED = {
    "SKILL.md", "agents/openai.yaml", "assets/HANDOFF.md", "references/runner.md",
    "package.json", "scripts/run_task.ps1", "src/run-task.ts",
}
# The Python layout before runtime T003, still recognized so --update can replace and delete it.
LEGACY_PACKAGES = ("scripts/agent_handoff", "scripts/verification", "scripts/runtime_common", "scripts/tests")
LEGACY_FIXED = {"scripts/run_task.py", "scripts/test_run_task.py"}


def legacy(name):
    path = PurePosixPath(name)
    return (name in LEGACY_FIXED
            or (path.parent == PurePosixPath("scripts/fixtures") and path.suffix == ".jsonl")
            or (name.startswith(tuple(package + "/" for package in LEGACY_PACKAGES))
                and path.suffix == ".py")
            or (path.parent == PurePosixPath("scripts")
                and path.name.startswith("test_") and path.suffix == ".py"))


def selected(name):
    path = PurePosixPath(name)
    return (name in FIXED
            or (name.startswith("src/") and path.suffix == ".ts")
            or (name.startswith("test/") and path.suffix in (".ts", ".mjs", ".jsonl"))
            or legacy(name))


def validate_names(names, complete=True):
    seen = set()
    for name in names:
        parts = name.split("/")
        if (not selected(name) or "\\" in name
                or any(not part or part in (".", "..") or part.endswith((".", " "))
                       or re.search(r'[\x00-\x1f<>:"|?*]', part)
                       or re.fullmatch(r"(?i)(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?", part)
                       for part in parts)
                or name.casefold() in seen):
            raise ValueError("unsafe or duplicate package path")
        seen.add(name.casefold())
    if complete and not FIXED.issubset(names):
        raise ValueError("package is missing required files")


def git(source, *args):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0",
               GIT_NO_REPLACE_OBJECTS="1")
    try:
        result = subprocess.run(["git", "-C", str(source), *args], capture_output=True,
                                timeout=30, check=False, env=env)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError("git could not complete (unavailable or timed out)") from exc
    if result.returncode:
        # Git diagnostics can contain credentials from remote URLs or configuration.
        raise ValueError("git " + args[0] + " failed; inspect the source repository locally")
    return result.stdout


def validate_source(source):
    top = git(source, "rev-parse", "--show-toplevel").decode("utf-8").strip()
    if Path(top).resolve() != source:
        raise ValueError("--source must be the repository root")
    origins = git(source, "config", "--get-all", "remote.origin.url").decode("utf-8").splitlines()
    pattern = r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)delimka/BT-agent-runtime(?:\.git)?/?"
    if len(origins) != 1 or not re.fullmatch(pattern, origins[0], re.IGNORECASE):
        raise ValueError("source origin must be " + REPOSITORY)
    if git(source, "status", "--porcelain=v1", "-z", "--untracked-files=all",
           "--ignore-submodules=none"):
        raise ValueError("source has tracked changes or untracked files")


def text_bytes(data):
    return data.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")


def digest(data):
    return hashlib.sha256(text_bytes(data)).hexdigest()


def read_commit(source, commit):
    if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("commit must be a full lowercase 40-character SHA")
    resolved = git(source, "rev-parse", "--verify", commit + "^{commit}").decode().strip()
    if resolved != commit:
        raise ValueError("pin must identify a commit directly")
    files = {}
    tree = git(source, "ls-tree", "-r", "-z", "--full-tree", commit)
    for record in tree.split(b"\0"):
        if not record:
            continue
        info, raw_name = record.split(b"\t", 1)
        mode, kind, oid = info.decode("ascii").split()
        name = raw_name.decode("utf-8")
        namespaces = PACKAGES + LEGACY_PACKAGES + ("scripts/fixtures",)
        namespace = (name in namespaces
                     or name.startswith(tuple(package + "/" for package in namespaces))
                     or any(required.startswith(name + "/") for required in FIXED))
        if mode not in ("100644", "100755") or kind != "blob":
            if selected(name) or namespace:
                raise ValueError("selected source contains a symlink or submodule")
            continue
        if selected(name):
            files[name] = oid
    validate_names(files)
    return {name: text_bytes(git(source, "cat-file", "blob", oid))
            for name, oid in sorted(files.items())}


def safe_path(path):
    if not path.is_relative_to(ROOT):
        raise ValueError("destination escapes workspace")
    for candidate in (path, *path.parents):
        if candidate == ROOT:
            break
        try:
            info = candidate.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 1024:
            raise ValueError("destination contains a symlink or reparse point")
        if candidate != path and not stat.S_ISDIR(info.st_mode):
            raise ValueError("destination parent is not a directory")
    return path


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("lock contains duplicate keys")
        result[key] = value
    return result


def read_lock():
    safe_path(LOCK)
    if not LOCK.exists():
        return None
    lock = json.loads(LOCK.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    if (not isinstance(lock, dict)
            or set(lock) != {"schema_version", "repository", "commit", "files"}
            or type(lock["schema_version"]) is not int or lock["schema_version"] != 1
            or lock["repository"] != REPOSITORY
            or not isinstance(lock["commit"], str)
            or not re.fullmatch(r"[0-9a-f]{40}", lock["commit"])
            or not isinstance(lock["files"], dict)):
        raise ValueError("malformed runtime lock")
    # A lock written before T003 lists the Python layout; the pinned commit's own files are checked in full.
    validate_names(lock["files"], complete=False)
    if any(not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value)
           for value in lock["files"].values()):
        raise ValueError("malformed package hashes")
    return lock


def validate_snapshot(expected):
    safe_path(TARGET)
    actual = {}
    for directory, dirs, files in os.walk(TARGET, followlinks=False):
        for name in dirs + files:
            path = safe_path(Path(directory) / name)
            relative = path.relative_to(TARGET).as_posix()
            if selected(relative):
                if not path.is_file():
                    raise ValueError("selected destination is not a regular file")
                actual[relative] = digest(path.read_bytes())
    if actual != expected:
        raise ValueError("snapshot differs from its baseline (changed, missing or extra managed files)")


def atomic_write(path, data):
    safe_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".runtime-sync-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path, help="clean canonical repository root")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="validate pin and snapshot without writes")
    mode.add_argument("--update", action="store_true", help="adopt a reviewed immutable commit")
    parser.add_argument("--ref", help="full lowercase commit SHA; required with --update")
    args = parser.parse_args()
    if (args.update and not args.ref) or (args.check and args.ref is not None):
        parser.error("--ref is required only with --update")
    source = args.source.resolve()
    validate_source(source)
    lock = read_lock()
    if args.check and lock is None:
        raise ValueError("no runtime lock; bootstrap with --update --ref after reviewing source parity")
    files = read_commit(source, args.ref if args.update else lock["commit"])
    hashes = {name: digest(data) for name, data in files.items()}
    if args.check and hashes != lock["files"]:
        raise ValueError("lock hashes do not match the pinned source commit")
    validate_snapshot(lock["files"] if lock else hashes)
    if args.check:
        print(f"Runtime snapshot matches {lock['commit']} ({len(files)} files).")
        return
    # Preflight every destination, including removed paths, before the first write.
    for name in set(files) | set(lock["files"] if lock else {}):
        path = safe_path(TARGET / name)
        if path.exists() and not path.is_file():
            raise ValueError("destination is not a regular file")
    for name, data in files.items():
        atomic_write(TARGET / name, data)
    for name in sorted(set(lock["files"] if lock else {}) - set(files)):
        safe_path(TARGET / name).unlink()
    updated = {"schema_version": 1, "repository": REPOSITORY,
               "commit": args.ref, "files": hashes}
    atomic_write(LOCK, (json.dumps(updated, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    print(f"Pinned runtime {args.ref} ({len(files)} files).")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        # Do not echo file contents, remote configuration or credential-bearing paths.
        print("Runtime sync failed: " + (str(exc) if isinstance(exc, ValueError)
                                         else type(exc).__name__), file=sys.stderr)
        sys.exit(1)
