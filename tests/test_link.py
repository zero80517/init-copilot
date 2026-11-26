import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LINK = REPO / "template" / ".agents" / "skills" / "copilot-updater" / "scripts" / "link.py"


def link(command, root):
    return subprocess.run(
        [sys.executable, str(LINK), command, "--root", str(root)],
        capture_output=True, encoding="utf-8",
    )


def git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, encoding="utf-8", check=True
    ).stdout


class LinkTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        # A space, Cyrillic and a cmd.exe metacharacter.
        self.root = self.base / "мой copilot & co"
        skill = self.root / ".agents" / "skills" / "demo"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("demo skill", encoding="utf-8")

    def through_link(self, root):
        return (root / ".claude" / "skills" / "demo" / "SKILL.md").read_text(encoding="utf-8")

    def assert_ok(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_create_then_verify(self):
        self.assert_ok(link("create", self.root))
        self.assertEqual(self.through_link(self.root), "demo skill")
        self.assert_ok(link("verify", self.root))

    def test_verify_fails_without_link(self):
        self.assertTrue(LINK.is_file(), "link.py is missing")
        self.assertEqual(link("verify", self.root).returncode, 1)

    def test_create_is_idempotent(self):
        git(self.root, "init", "-q")
        self.assert_ok(link("create", self.root))
        self.assert_ok(link("create", self.root))
        exclude = (self.root / ".git" / "info" / "exclude").read_text(encoding="utf-8")
        self.assertEqual(exclude.splitlines().count("/.claude/skills"), 1)

    def test_refuses_real_directory(self):
        real = self.root / ".claude" / "skills"
        real.mkdir(parents=True)
        (real / "x.md").write_text("mine", encoding="utf-8")
        result = link("create", self.root)
        self.assertEqual(result.returncode, 1)
        self.assertIn(".claude", result.stderr)
        self.assertEqual((real / "x.md").read_text(encoding="utf-8"), "mine")

    def test_repairs_after_move(self):
        self.assert_ok(link("create", self.root))
        moved = self.base / "новое место"
        os.rename(self.root, moved)
        self.assert_ok(link("create", moved))
        self.assert_ok(link("verify", moved))
        self.assertEqual(self.through_link(moved), "demo skill")

    def copied(self):
        """What copying a Copilot on Windows leaves: the link becomes a real folder of copies."""
        real = self.root / ".claude" / "skills"
        shutil.copytree(self.root / ".agents" / "skills", real)
        return real

    def test_replaces_an_identical_copy(self):
        real = self.copied()
        # Line endings alone do not make it a different file.
        (real / "demo" / "SKILL.md").write_bytes(b"demo skill")
        self.assert_ok(link("create", self.root))
        self.assert_ok(link("verify", self.root))
        self.assertEqual(self.through_link(self.root), "demo skill")

    def test_refuses_a_copy_that_differs(self):
        real = self.copied()
        (real / "demo" / "SKILL.md").write_text("edited here", encoding="utf-8")
        result = link("create", self.root)
        self.assertEqual(result.returncode, 1)
        self.assertIn("demo/SKILL.md", result.stderr)
        self.assertEqual((real / "demo" / "SKILL.md").read_text(encoding="utf-8"), "edited here")

    def test_refuses_a_copy_with_an_extra_file(self):
        real = self.copied()
        (real / "demo" / "only-here.md").write_text("mine", encoding="utf-8")
        self.assertEqual(link("create", self.root).returncode, 1)
        self.assertTrue((real / "demo" / "only-here.md").is_file())

    def test_replacing_a_link_keeps_the_old_target(self):
        other = self.base / "other"
        other.mkdir()
        (other / "keep.md").write_text("keep", encoding="utf-8")
        (self.root / ".claude").mkdir()
        if os.name == "nt":
            subprocess.run(
                ["cmd", "/c", "mklink", "/J", str(self.base / "tmp-link"), str(other)],
                check=True, capture_output=True,
            )
            os.rename(self.base / "tmp-link", self.root / ".claude" / "skills")
        else:
            os.symlink(other, self.root / ".claude" / "skills")
        self.assert_ok(link("create", self.root))
        self.assertEqual((other / "keep.md").read_text(encoding="utf-8"), "keep")
        self.assert_ok(link("verify", self.root))

    def test_git_does_not_see_link(self):
        git(self.root, "init", "-q")
        self.assert_ok(link("create", self.root))
        git(self.root, "add", "-A")
        self.assertEqual(git(self.root, "ls-files", ".claude"), "")
        self.assertIn(".agents/skills/demo/SKILL.md", git(self.root, "ls-files"))


if __name__ == "__main__":
    unittest.main()
