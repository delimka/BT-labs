"""install_studio.py against a temporary studio repository; no network, no real project."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import install_studio as studio  # noqa: E402


def git(folder, *args):
    subprocess.run(["git", "-C", str(folder), *args], check=True, capture_output=True, timeout=30)


class InstallStudioTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.source = root / "studio"
        self.target = root / "project"
        self.source.mkdir()
        self.target.mkdir()
        git(self.source, "init", "-q")
        git(self.source, "config", "user.email", "test@example.invalid")
        git(self.source, "config", "user.name", "test")
        self.commit({
            ".agents/skills/testing/SKILL.md": "---\nname: testing\ndescription: Use when testing.\n---\n# Testing\n",
            ".agents/skills/design/SKILL.md": "---\nname: design\ndescription: Use for screens.\n---\n",
            ".agents/skills/design/products/leak.md": "private",
            ".agents/vendor/README.md": "vendor",
            ".agents/BEST_PRACTICES.md": "lessons\r\n",
            ".claude/agents/developer.md": "role",
            "AGENTS.md": "STUDIO-OWN-AGENTS-FILE",
            "products/app/prd.md": "private plan",
            "docs/HANDOFF.md": "private handoff",
        })
        self.messages = []

    def tearDown(self):
        self.temp.cleanup()

    def commit(self, files, removed=()):
        for name, text in files.items():
            path = self.source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text.encode("utf-8"))
        for name in removed:
            (self.source / name).unlink()
        git(self.source, "add", "-A", "-f")
        git(self.source, "commit", "-q", "-m", "studio")

    def install(self, **options):
        return studio.install(self.target, self.source, init=False, out=self.messages.append, **options)

    def read(self, name):
        return (self.target / name).read_text(encoding="utf-8")

    def test_first_install_copies_skills_roles_and_rules_but_nothing_private(self):
        self.install()
        self.assertEqual(self.read(".agents/skills/testing/SKILL.md"), self.read(".claude/skills/testing/SKILL.md"))
        self.assertEqual(self.read(".claude/agents/developer.md"), "role")
        self.assertEqual(self.read(".agents/BEST_PRACTICES.md"), "lessons\n")
        for private in ("products/app/prd.md", "docs/HANDOFF.md", ".agents/skills/design/products/leak.md"):
            self.assertFalse((self.target / private).exists(), private)
        agents = self.read("AGENTS.md")
        self.assertIn("- `.agents/skills/testing/SKILL.md`: Use when testing.", agents)
        self.assertNotIn("STUDIO-OWN-AGENTS-FILE", agents)
        self.assertTrue(self.read("CLAUDE.md").startswith("@AGENTS.md"))
        lock = json.loads(self.read("studio.lock.json"))
        self.assertEqual(len(lock["commit"]), 40)
        self.assertIn(".claude/skills/design/SKILL.md", lock["files"])

    def test_a_second_install_needs_update_and_update_needs_an_install(self):
        with self.assertRaisesRegex(studio.InstallError, "nothing to update"):
            self.install(update=True)
        self.install()
        with self.assertRaisesRegex(studio.InstallError, "use --update"):
            self.install()

    def test_update_replaces_unchanged_files_removes_dropped_ones_and_keeps_project_files(self):
        self.install()
        (self.target / "AGENTS.md").write_text("project rules", encoding="utf-8")
        self.commit({".agents/skills/testing/SKILL.md": "---\ndescription: v2\n---\n"},
                    removed=[".agents/skills/design/SKILL.md"])
        self.install(update=True)
        self.assertIn("v2", self.read(".claude/skills/testing/SKILL.md"))
        self.assertFalse((self.target / ".agents/skills/design/SKILL.md").exists())
        self.assertFalse((self.target / ".claude/skills/design").exists())
        self.assertEqual(self.read("AGENTS.md"), "project rules")

    def test_a_file_changed_in_the_project_stops_the_update_unless_forced(self):
        self.install()
        (self.target / ".agents/skills/testing/SKILL.md").write_text("local edit", encoding="utf-8")
        self.commit({".agents/skills/testing/SKILL.md": "---\ndescription: v2\n---\n"})
        with self.assertRaisesRegex(studio.InstallError, r"\.agents/skills/testing/SKILL\.md"):
            self.install(update=True)
        self.assertEqual(self.read(".agents/skills/testing/SKILL.md"), "local edit")
        self.install(update=True, force=True)
        self.assertIn("v2", self.read(".agents/skills/testing/SKILL.md"))

    def test_an_existing_different_file_in_the_way_is_a_conflict(self):
        (self.target / ".claude/agents").mkdir(parents=True)
        (self.target / ".claude/agents/developer.md").write_text("our own role", encoding="utf-8")
        with self.assertRaisesRegex(studio.InstallError, "developer.md"):
            self.install()
        self.assertFalse((self.target / "studio.lock.json").exists())

    def test_a_lock_naming_a_project_file_is_refused_and_the_file_kept(self):
        self.install()
        lock = json.loads(self.read("studio.lock.json"))
        (self.target / "src").mkdir()
        (self.target / "src/app.ts").write_text("code", encoding="utf-8")
        lock["files"]["src/app.ts"] = studio.digest(b"code")
        (self.target / "studio.lock.json").write_text(json.dumps(lock), encoding="utf-8")
        with self.assertRaisesRegex(studio.InstallError, "unknown format"):
            self.install(update=True)
        self.assertEqual(self.read("src/app.ts"), "code")

    def test_the_studio_itself_is_not_a_target(self):
        with self.assertRaisesRegex(studio.InstallError, "not into the studio"):
            studio.install(self.source, self.source, init=False, out=self.messages.append)


if __name__ == "__main__":
    unittest.main()
