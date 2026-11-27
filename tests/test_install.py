import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
INSTALLER = REPO / "installer" / "copilot.py"
GIT_ENV = dict(
    os.environ,
    GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="test@example.invalid",
    GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="test@example.invalid",
)


def git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), "-c", "core.quotepath=false", *args],
        capture_output=True, encoding="utf-8", check=True,
    ).stdout


def run(script, *args):
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True, encoding="utf-8", env=GIT_ENV,
    )


def sha(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def files_under(root):
    return sorted(
        p.relative_to(root).as_posix() for p in root.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    )


class InstallTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.target = self.base / "мой copilot"
        self.version = "0.2.0"

    def install(self, target=None, installer=INSTALLER):
        return run(installer, "install", "--target", str(target or self.target))

    def installed(self):
        result = self.install()
        self.assertEqual(result.returncode, 0, result.stderr)

    def refused(self, result):
        self.assertTrue(INSTALLER.is_file(), "copilot.py is missing")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_install_layout(self):
        self.installed()
        for path in ("AGENTS.md", "CLAUDE.md", "GLOSSARY.md", "tasks/README.md",
                     "llm-wiki/wiki/index.md", "llm-wiki/wiki/log.md"):
            self.assertTrue((self.target / path).is_file(), path)
        for path in (".agents/skills", ".claude/skills", "config", "tasks", "tools",
                     "llm-wiki/raw", "llm-wiki/wiki/projects"):
            self.assertTrue((self.target / path).is_dir(), path)
        self.assertEqual((self.target / "CLAUDE.md").read_text(encoding="utf-8").strip(),
                         "@AGENTS.md")
        self.assertEqual((REPO / "VERSION").read_text(encoding="utf-8").strip(), self.version)

    def test_manifest_covers_exactly_template(self):
        self.installed()
        manifest = json.loads(
            (self.target / ".copilot" / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["version"], self.version)
        self.assertEqual(sorted(manifest["files"]), files_under(REPO / "template"))
        for path, digest in manifest["files"].items():
            self.assertEqual(digest, sha(self.target / path), path)
        self.assertIn(".copilot/manifest.json", git(self.target, "ls-files"))

    def test_link_works(self):
        self.installed()
        script = self.target / ".claude/skills/task-manager/scripts/tasks.py"
        self.assertTrue(script.is_file())

    def test_refuses_non_empty_target(self):
        self.target.mkdir()
        (self.target / "mine.txt").write_text("mine", encoding="utf-8")
        self.refused(self.install())
        self.assertEqual(files_under(self.target), ["mine.txt"])

    def test_refuses_file_target(self):
        self.target.write_text("mine", encoding="utf-8")
        self.refused(self.install())

    def test_accepts_empty_directory(self):
        self.target.mkdir()
        self.installed()

    def test_refuses_target_inside_source(self):
        source = self.base / "source"
        for name in ("installer", "template", "seed"):
            if (REPO / name).is_dir():
                shutil.copytree(REPO / name, source / name)
        shutil.copy(REPO / "VERSION", source / "VERSION")
        inside = source / "copilot"
        self.refused(self.install(inside, source / "installer" / "copilot.py"))
        self.assertFalse(inside.exists())

    def test_no_remote_and_clean_tree(self):
        self.installed()
        self.assertEqual(git(self.target, "remote"), "")
        self.assertEqual(git(self.target, "status", "--porcelain"), "")
        self.assertEqual(git(self.target, "log", "--format=%s").splitlines(),
                         [f"copilot: install {self.version}"])
        self.assertEqual(git(self.target, "config", "--local", "core.autocrlf").strip(), "false")
        self.assertEqual(git(self.target, "ls-files", ".claude"), "")

    def test_global_ignore_rules_do_not_hide_copilot_files(self):
        ignore = self.base / "global-ignore"
        ignore.write_text("*.log\ntools/\n", encoding="utf-8")
        config = self.base / "gitconfig"
        config.write_text(f"[core]\n\texcludesFile = {ignore.as_posix()}\n", encoding="utf-8")
        env = dict(GIT_ENV, GIT_CONFIG_GLOBAL=str(config))
        result = subprocess.run(
            [sys.executable, str(INSTALLER), "install", "--target", str(self.target)],
            capture_output=True, encoding="utf-8", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        for relative in ("tasks/a/source/tracker/error.log", "tools/mine.py"):
            path = self.target / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.target), "add", "-A"], check=True, env=env)
        tracked = subprocess.run(
            ["git", "-C", str(self.target), "ls-files"],
            capture_output=True, encoding="utf-8", check=True, env=env).stdout.splitlines()
        self.assertIn("tasks/a/source/tracker/error.log", tracked)
        self.assertIn("tools/mine.py", tracked)

    def test_seed_table_matches_script(self):
        self.installed()
        script = self.target / ".agents/skills/task-manager/scripts/tasks.py"
        result = run(script, "--root", str(self.target), "list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(git(self.target, "status", "--porcelain"), "")

    def test_source_path_not_recorded(self):
        self.installed()
        needles = (str(REPO), REPO.as_posix())
        for path in git(self.target, "ls-files").splitlines():
            text = (self.target / path).read_text(encoding="utf-8")
            for needle in needles:
                self.assertNotIn(needle, text, path)
        for needle in needles:
            self.assertNotIn(needle, git(self.target, "log", "--format=%B"))


class ReleaseTest(unittest.TestCase):
    def test_this_version_has_a_migration_note(self):
        version = (REPO / "VERSION").read_text(encoding="utf-8").strip()
        self.assertTrue((REPO / "migrations" / f"{version}.md").is_file(), version)


if __name__ == "__main__":
    unittest.main()
