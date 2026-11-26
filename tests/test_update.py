import json
import shutil
import tempfile
import unittest
from pathlib import Path

from test_install import REPO, git, run

SKILL = ".agents/skills/demo/SKILL.md"
OTHER = ".agents/skills/demo/other.md"


def write(root, relative, text):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def read(root, relative):
    return (root / relative).read_bytes().decode("utf-8")


class UpdateCase(unittest.TestCase):
    """A Copilot installed from source 'v1'; each test shapes source 'v2'."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.v1 = self.base / "v1"
        for name in ("installer", "template", "seed"):
            shutil.copytree(REPO / name, self.v1 / name,
                            ignore=shutil.ignore_patterns("__pycache__"))
        write(self.v1, "VERSION", "0.1.0\n")
        write(self.v1, "template/" + SKILL, "one\n")
        write(self.v1, "template/" + OTHER, "other one\n")
        self.v2 = self.base / "v2"
        shutil.copytree(self.v1, self.v2)
        write(self.v2, "VERSION", "0.2.0\n")
        self.target = self.base / "мой copilot"
        self.ok(self.v1, "install")

    def call(self, source, command, *args):
        return run(source / "installer" / "copilot.py", command, "--target", str(self.target), *args)

    def ok(self, source, command, *args):
        result = self.call(source, command, *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def refused(self, source, command, *args):
        result = self.call(source, command, *args)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        return result.stderr

    def plan(self, source=None):
        return json.loads(self.ok(source or self.v2, "update-plan"))

    def commit(self, message="user change"):
        git(self.target, "add", "-A")
        git(self.target, "-c", "user.name=T", "-c", "user.email=t@example.invalid",
            "commit", "-q", "-m", message)

    def manifest(self):
        return json.loads(read(self.target, ".copilot/manifest.json"))

    def update(self, *choices):
        self.ok(self.v2, "update-apply", *choices)
        self.ok(self.v2, "update-finish")

    def assert_quiet(self, plan):
        for key in ("add", "replace", "delete", "conflicts"):
            self.assertEqual(plan[key], [], key)


class PlanTableTest(UpdateCase):
    def test_same_content_does_nothing(self):
        write(self.v2, "template/" + SKILL, "two\n")
        write(self.target, SKILL, "two\n")
        self.commit()
        plan = self.plan()
        self.assert_quiet(plan)
        self.update()
        self.assert_quiet(self.plan())

    def test_untouched_file_is_replaced(self):
        write(self.v2, "template/" + SKILL, "two\n")
        before = git(self.target, "rev-parse", "HEAD")
        plan = self.plan()
        self.assertEqual(plan["replace"], [SKILL])
        self.assertEqual((plan["from"], plan["to"]), ("0.1.0", "0.2.0"))
        self.assertEqual(read(self.target, SKILL), "one\n", "plan must change nothing")
        self.assertEqual(git(self.target, "status", "--porcelain"), "")
        self.update()
        self.assertEqual(read(self.target, SKILL), "two\n")
        self.assertEqual(git(self.target, "rev-parse", "HEAD~1"), before)
        self.assertEqual(git(self.target, "log", "-1", "--format=%s").strip(),
                         "copilot: update to 0.2.0")
        self.assertEqual(git(self.target, "status", "--porcelain"), "")

    def test_edit_with_unchanged_source_is_kept_silently(self):
        write(self.target, SKILL, "mine\n")
        self.commit()
        plan = self.plan()
        self.assert_quiet(plan)
        self.assertEqual(plan["kept"], [SKILL])
        self.update()
        self.assertEqual(read(self.target, SKILL), "mine\n")

    def test_both_changed_is_conflict_and_take_applies(self):
        write(self.v2, "template/" + SKILL, "two\n")
        write(self.target, SKILL, "mine\n")
        self.commit()
        [conflict] = self.plan()["conflicts"]
        self.assertEqual(conflict["path"], SKILL)
        self.assertIn("-mine", conflict["diff"])
        self.assertIn("+two", conflict["diff"])
        self.update("--take", SKILL)
        self.assertEqual(read(self.target, SKILL), "two\n")

    def test_keep_asks_again_only_when_source_changes(self):
        write(self.v2, "template/" + SKILL, "two\n")
        write(self.target, SKILL, "mine\n")
        self.commit()
        self.update("--keep", SKILL)
        self.assertEqual(read(self.target, SKILL), "mine\n")
        self.assert_quiet(self.plan())
        write(self.v2, "template/" + SKILL, "three\n")
        self.assertEqual([c["path"] for c in self.plan()["conflicts"]], [SKILL])

    def test_locally_deleted_and_changed_upstream_is_conflict(self):
        write(self.v2, "template/" + SKILL, "two\n")
        (self.target / SKILL).unlink()
        self.commit()
        self.assertEqual([c["path"] for c in self.plan()["conflicts"]], [SKILL])
        self.update("--keep", SKILL)
        self.assertFalse((self.target / SKILL).exists())

    def test_new_file_is_added(self):
        write(self.v2, "template/.agents/skills/new/SKILL.md", "new\n")
        self.assertEqual(self.plan()["add"], [".agents/skills/new/SKILL.md"])
        self.update()
        self.assertEqual(read(self.target, ".claude/skills/new/SKILL.md"), "new\n")
        self.assertIn(".agents/skills/new/SKILL.md", self.manifest()["files"])

    def test_new_upstream_over_different_local_file_is_conflict(self):
        write(self.v2, "template/.agents/skills/new/SKILL.md", "new\n")
        write(self.target, ".agents/skills/new/SKILL.md", "my own skill\n")
        self.commit()
        self.assertEqual([c["path"] for c in self.plan()["conflicts"]],
                         [".agents/skills/new/SKILL.md"])

    def test_removed_upstream_is_deleted(self):
        (self.v2 / "template" / OTHER).unlink()
        self.assertEqual(self.plan()["delete"], [OTHER])
        self.update()
        self.assertFalse((self.target / OTHER).exists())
        self.assertNotIn(OTHER, self.manifest()["files"])

    def test_removed_upstream_but_edited_is_conflict(self):
        (self.v2 / "template" / OTHER).unlink()
        write(self.target, OTHER, "mine\n")
        self.commit()
        self.assertEqual([c["path"] for c in self.plan()["conflicts"]], [OTHER])
        self.update("--keep", OTHER)
        self.assertEqual(read(self.target, OTHER), "mine\n")
        self.assertNotIn(OTHER, self.manifest()["files"])


class SafetyTest(UpdateCase):
    def test_crlf_copy_is_not_an_edit(self):
        for relative in self.manifest()["files"]:
            path = self.target / relative
            path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        self.commit("crlf")
        plan = self.plan()
        self.assert_quiet(plan)
        self.assertEqual(plan["kept"], [])
        write(self.v2, "template/" + SKILL, "two\n")
        self.assertEqual(self.plan()["replace"], [SKILL])

    def test_user_files_untouched(self):
        mine = {
            "GLOSSARY.md": "my glossary\n",
            "config/naming.md": "OP-\n",
            "tasks/a/README.md": "my task\n",
            "tools/tracker/tracker.py": "print()\n",
            ".agents/skills/demo/my-notes.md": "notes\n",
            "llm-wiki/wiki/index.md": "my index\n",
        }
        for relative, text in mine.items():
            write(self.target, relative, text)
        self.commit()
        write(self.v2, "seed/GLOSSARY.md", "upstream glossary\n")
        write(self.v2, "template/" + SKILL, "two\n")
        self.update()
        for relative, text in mine.items():
            self.assertEqual(read(self.target, relative), text, relative)

    def test_unresolved_conflict_changes_nothing(self):
        write(self.v2, "template/" + SKILL, "two\n")
        write(self.v2, "template/" + OTHER, "other two\n")
        write(self.target, SKILL, "mine\n")
        self.commit()
        self.assertIn(SKILL, self.refused(self.v2, "update-apply"))
        self.assertEqual(read(self.target, OTHER), "other one\n")
        self.assertEqual(git(self.target, "status", "--porcelain"), "")

    def test_wrong_choices_are_refused(self):
        write(self.v2, "template/" + SKILL, "two\n")
        self.refused(self.v2, "update-apply", "--take", "GLOSSARY.md")
        write(self.target, SKILL, "mine\n")
        self.commit()
        self.refused(self.v2, "update-apply", "--take", SKILL, "--keep", SKILL)

    def test_dirty_tree_refused(self):
        write(self.v2, "template/" + SKILL, "two\n")
        write(self.target, "tasks/unsaved.md", "x\n")
        self.assertIn("uncommitted", self.refused(self.v2, "update-apply"))
        self.assertEqual(read(self.target, SKILL), "one\n")

    def test_rerun_after_interrupted_apply(self):
        write(self.v2, "template/" + SKILL, "two\n")
        write(self.v2, "template/" + OTHER, "other two\n")
        write(self.v2, "migrations/0.2.0.md", "step\n")
        write(self.target, SKILL, "mine\n")
        self.commit()
        # What an apply leaves behind when it dies after its first file.
        manifest = self.manifest()
        manifest["updating_to"] = "0.2.0"
        write(self.target, ".copilot/manifest.json", json.dumps(manifest))
        write(self.target, OTHER, "other two\n")
        plan = self.plan()
        self.assertEqual([c["path"] for c in plan["conflicts"]], [SKILL])
        self.assertEqual(plan["migrations"], ["migrations/0.2.0.md"])
        self.update("--keep", SKILL)
        self.assertEqual(read(self.target, SKILL), "mine\n")
        self.assertEqual(read(self.target, OTHER), "other two\n")
        self.assertEqual(self.manifest()["version"], "0.2.0")
        self.assertNotIn("updating_to", self.manifest())

    def test_apply_can_run_twice_with_same_choices(self):
        write(self.v2, "template/" + SKILL, "two\n")
        write(self.target, SKILL, "mine\n")
        self.commit()
        self.ok(self.v2, "update-apply", "--take", SKILL)
        self.update("--take", SKILL)
        self.assertEqual(read(self.target, SKILL), "two\n")

    def test_version_changes_only_on_finish(self):
        self.ok(self.v2, "update-apply")
        self.assertEqual(self.manifest()["version"], "0.1.0")
        self.assertEqual(self.manifest()["updating_to"], "0.2.0")
        self.assertEqual(self.plan()["from"], "0.1.0")
        self.ok(self.v2, "update-finish")
        self.assertEqual(self.manifest()["version"], "0.2.0")

    def test_finish_without_apply_refused(self):
        self.refused(self.v2, "update-finish")
        self.assertEqual(self.manifest()["version"], "0.1.0")

    def test_finish_commits_migration_changes_and_repairs_link(self):
        self.ok(self.v2, "update-apply")
        write(self.target, "config/migrated.md", "done\n")
        moved = self.base / "moved"
        self.target.rename(moved)
        self.target = moved
        self.ok(self.v2, "update-finish")
        self.assertTrue((moved / ".claude/skills/demo/SKILL.md").is_file())
        self.assertIn("config/migrated.md", git(moved, "ls-files"))

    def test_nothing_to_update_makes_no_commit(self):
        before = git(self.target, "rev-parse", "HEAD")
        self.ok(self.v1, "update-apply")
        self.ok(self.v1, "update-finish")
        self.assertEqual(git(self.target, "rev-parse", "HEAD"), before)

    def test_migrations_ordered_numerically(self):
        write(self.v2, "VERSION", "0.10.0\n")
        for version in ("0.10.0", "0.9.0", "0.1.0", "0.11.0", "0.2.0"):
            write(self.v2, f"migrations/{version}.md", "step\n")
        write(self.v2, "migrations/README.md", "how\n")
        self.assertEqual(self.plan()["migrations"], [
            "migrations/0.2.0.md", "migrations/0.9.0.md", "migrations/0.10.0.md"])

    def test_downgrade_refused(self):
        write(self.v2, "VERSION", "0.0.9\n")
        self.assertIn("older", self.refused(self.v2, "update-plan"))
        self.refused(self.v2, "update-apply")

    def test_not_a_copilot_refused(self):
        self.target = self.base / "elsewhere"
        self.target.mkdir()
        self.assertIn("not a Copilot", self.refused(self.v2, "update-plan"))

    def test_update_records_no_source_path(self):
        write(self.v2, "template/" + SKILL, "two\n")
        self.update()
        for needle in (str(self.v2), self.v2.as_posix()):
            self.assertNotIn(needle, read(self.target, ".copilot/manifest.json"))
            self.assertNotIn(needle, git(self.target, "log", "--format=%B"))


if __name__ == "__main__":
    unittest.main()
