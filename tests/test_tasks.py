import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TASKS = REPO / "template" / ".agents" / "skills" / "task-manager" / "scripts" / "tasks.py"
NOW = "2026-11-18T12:00:00+05:00"  # a Wednesday
HEADER = "|Task|Priority|Status|Commentary|"


def git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, encoding="utf-8", check=True
    ).stdout


class TasksCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "мой copilot"
        (self.root / "tasks").mkdir(parents=True)
        git(self.root, "init", "-q")
        git(self.root, "config", "user.name", "Test")
        git(self.root, "config", "user.email", "test@example.invalid")
        git(self.root, "config", "core.quotepath", "false")

    def run_tasks(self, *args, now=NOW):
        return subprocess.run(
            [sys.executable, str(TASKS), "--root", str(self.root), "--now", now, *args],
            capture_output=True, encoding="utf-8",
        )

    def ok(self, *args, now=NOW):
        result = self.run_tasks(*args, now=now)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def refused(self, *args, now=NOW):
        self.assertTrue(TASKS.is_file(), "tasks.py is missing")
        result = self.run_tasks(*args, now=now)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        return result

    def new(self, name, priority="medium", now=NOW):
        return self.ok("create", name, "--priority", priority, now=now)

    def readme(self, name):
        return self.root / "tasks" / name / "README.md"

    def text(self, name):
        return self.readme(name).read_text(encoding="utf-8")

    def table(self):
        return (self.root / "tasks" / "README.md").read_text(encoding="utf-8")

    def rows(self):
        lines = [line for line in self.table().splitlines() if line.startswith("|")]
        self.assertEqual(lines[0], HEADER)
        return lines[2:]


class CreateTest(TasksCase):
    def test_create_makes_folder_table_and_commit(self):
        (self.root / "unrelated.txt").write_text("x", encoding="utf-8")
        git(self.root, "add", "unrelated.txt")
        self.new("a")
        for sub in ("source/tracker", "source/input", "plan", "adr"):
            self.assertTrue((self.root / "tasks" / "a" / sub).is_dir(), sub)
        self.assertEqual(self.rows(), ["|[a](a/README.md)|medium|todo||"])
        for heading in ("## Overview", "## Current state", "## Next step", "## Decisions", "## Log"):
            self.assertIn(heading, self.text("a"))
        self.assertEqual(git(self.root, "log", "-1", "--format=%s").strip(), "task: create a")
        committed = git(self.root, "show", "--name-only", "--format=", "HEAD").split()
        self.assertEqual(sorted(committed), ["tasks/README.md", "tasks/a/README.md"])
        self.assertIn("unrelated.txt", git(self.root, "diff", "--cached", "--name-only"))

    def test_create_copies_source_into_tracker(self):
        fetched = self.root.parent / "fetched"
        (fetched / "attachments").mkdir(parents=True)
        (fetched / "item.md").write_text("item", encoding="utf-8")
        (fetched / "attachments" / "a.txt").write_text("a", encoding="utf-8")
        self.ok("create", "OP-1", "--priority", "high", "--tracker", "1",
                "--projects", "x,y", "--source", str(fetched))
        tracker = self.root / "tasks" / "OP-1" / "source" / "tracker"
        self.assertEqual((tracker / "item.md").read_text(encoding="utf-8"), "item")
        self.assertIn("tracker: 1\n", self.text("OP-1"))
        self.assertIn("projects: x, y\n", self.text("OP-1"))
        self.assertIn("tasks/OP-1/source/tracker/attachments/a.txt", git(self.root, "ls-files"))

    def test_create_rejects_bad_names(self):
        for name in ("a b", "a/b", "a\\b", "x.", ".x", "README.md", "a:b", "con", ""):
            with self.subTest(name=name):
                self.refused("create", name, "--priority", "low")
        self.assertEqual([p.name for p in (self.root / "tasks").iterdir()], [])

    def test_create_allows_recommended_name(self):
        self.new("riso-docs-update-README.md")

    def test_name_clash_suggests_suffix(self):
        archived = self.root / "llm-wiki" / "raw" / "tasks" / "OP-6444"
        archived.mkdir(parents=True)
        result = self.refused("create", "op-6444", "--priority", "low")
        self.assertIn("op-6444-2", result.stderr)

    def test_create_without_git_reports_and_keeps_files(self):
        git(self.root, "config", "commit.gpgsign", "true")
        git(self.root, "config", "gpg.program", "no-such-program")
        result = self.refused("create", "a", "--priority", "low")
        self.assertIn("commit", result.stderr)
        self.assertTrue(self.readme("a").is_file())


class StateTest(TasksCase):
    def test_start_warns_only_about_higher_priority(self):
        self.new("high-todo", "high")
        self.new("high-stalled", "high")
        self.ok("set", "high-stalled", "--status", "stalled", "--commentary", "review")
        self.new("other-medium", "medium")
        self.new("low-one", "low")
        self.new("mine", "medium")
        out = self.ok("start", "mine").stdout
        warnings = [line for line in out.splitlines() if line.startswith("WARNING")]
        self.assertEqual(
            warnings, ["WARNING: higher-priority task not finished: high-todo (high, todo)"])
        self.assertIn("status: in progress\n", self.text("mine"))

    def test_stalled_requires_commentary(self):
        self.new("a")
        self.refused("set", "a", "--status", "stalled")
        self.assertIn("status: todo\n", self.text("a"))
        self.ok("set", "a", "--status", "stalled", "--commentary", "waiting for review")
        self.refused("set", "a", "--commentary", "")
        self.ok("start", "a")
        self.assertEqual(self.rows(), ["|[a](a/README.md)|medium|in progress||"])

    def test_set_priority_sorts_table(self):
        self.new("b", "low")
        self.new("a", "low")
        self.ok("set", "b", "--priority", "high")
        self.assertEqual([row.split("|")[1] for row in self.rows()],
                         ["[b](b/README.md)", "[a](a/README.md)"])

    def test_set_rejects_unknown_values_and_tasks(self):
        self.new("a")
        self.refused("set", "a", "--status", "blocked")
        self.refused("set", "a", "--priority", "urgent")
        self.refused("set", "nope", "--priority", "low")
        self.refused("set", "a")
        self.refused("touch", "../tasks/a")

    def test_body_preserved(self):
        self.new("a")
        body = "\n# Заголовок\n\n---\nstatus: not frontmatter\r\ntrailing  \n\tтаб\n"
        head = self.text("a").split("\n---\n", 1)[0] + "\n---\n"
        self.readme("a").write_bytes((head + body).encode("utf-8"))
        self.ok("touch", "a", now="2026-11-18T13:00:00+05:00")
        data = self.readme("a").read_bytes().decode("utf-8")
        self.assertEqual(data.split("\n---\n", 1)[1], body)
        self.assertIn("updated: 2026-11-18T13:00:00+05:00\n", data)

    def test_commentary_with_pipe_newline_cyrillic(self):
        self.new("a")
        self.ok("set", "a", "--status", "stalled", "--commentary", 'ждём | ревью\n"вторая" строка')
        self.assertEqual(self.rows(),
                         ['|[a](a/README.md)|medium|stalled|ждём \\| ревью "вторая" строка|'])
        self.ok("touch", "a")
        self.assertEqual(self.rows(),
                         ['|[a](a/README.md)|medium|stalled|ждём \\| ревью "вторая" строка|'])

    def test_broken_frontmatter_is_reported(self):
        self.new("good")
        self.new("bad")
        broken = "status: in progress\nno delimiters here\n"
        self.readme("bad").write_bytes(broken.encode("utf-8"))
        result = self.ok("list")
        self.assertIn("|[good](good/README.md)|medium|todo||", result.stdout)
        self.assertIn("bad", result.stderr)
        self.assertEqual(self.readme("bad").read_bytes().decode("utf-8"), broken)
        self.assertTrue(any("unreadable" in row and "bad" in row for row in self.rows()))

    def test_hand_edited_values_are_checked(self):
        self.new("good")
        self.new("bad")
        for old, new in (("priority: medium", "priority: urgent"),
                         ("updated: " + NOW, "updated: yesterday")):
            with self.subTest(new=new):
                original = self.text("bad")
                self.readme("bad").write_bytes(original.replace(old, new).encode("utf-8"))
                result = self.ok("list")
                self.assertIn("bad", result.stderr)
                self.assertIn("[good]", result.stdout)
                self.readme("bad").write_bytes(original.encode("utf-8"))


FRIDAY = "2026-11-20T15:00:00+05:00"
MONDAY_EARLY = "2026-11-23T14:00:00+05:00"
MONDAY_LATE = "2026-11-23T16:00:00+05:00"


class InactivityTest(TasksCase):
    def started(self, name, when):
        self.new(name, now=when)
        self.ok("start", name, now=when)

    def test_weekend_does_not_count(self):
        self.started("a", FRIDAY)
        self.ok("check", now=MONDAY_EARLY)
        self.assertIn("status: in progress\n", self.text("a"))

    def test_over_one_working_day_stalls(self):
        self.started("a", FRIDAY)
        result = self.ok("check", now=MONDAY_LATE)
        self.assertIn("a", result.stdout)
        self.assertIn("status: stalled\n", self.text("a"))
        self.assertIn("commentary: stopped suddenly\n", self.text("a"))
        self.assertIn(f"updated: {FRIDAY}\n", self.text("a"))
        self.assertEqual(self.rows(), ["|[a](a/README.md)|medium|stalled|stopped suddenly|"])

    def test_offsets_are_compared_correctly(self):
        self.started("a", "2026-11-18T10:00:00+00:00")
        self.ok("check", now="2026-11-19T14:00:00+05:00")  # 23 hours later
        self.assertIn("status: in progress\n", self.text("a"))

    def test_only_in_progress_stalls(self):
        self.new("todo-one", now=FRIDAY)
        self.new("done-one", now=FRIDAY)
        self.ok("set", "done-one", "--status", "done", now=FRIDAY)
        self.ok("check", now="2026-12-23T16:00:00+05:00")
        self.assertIn("status: todo\n", self.text("todo-one"))
        self.assertIn("status: done\n", self.text("done-one"))

    def test_list_runs_check(self):
        self.started("a", FRIDAY)
        self.assertIn("|stalled|stopped suddenly|", self.ok("list", now=MONDAY_LATE).stdout)


class ArchiveTest(TasksCase):
    def archived(self, name):
        return self.root / "llm-wiki" / "raw" / "tasks" / name

    def solve(self, name, priority="medium"):
        self.new(name, priority)
        self.ok("set", name, "--status", "done")
        self.ok("archive", name, "--outcome", "solved")

    def test_archive_solved_requires_done(self):
        self.new("a")
        self.ok("start", "a")
        self.refused("archive", "a", "--outcome", "solved")
        self.assertTrue(self.readme("a").is_file())
        self.assertFalse(self.archived("a").exists())

    def test_archive_does_not_commit(self):
        self.solve("a")
        self.assertEqual(git(self.root, "log", "-1", "--format=%s").strip(), "task: create a")

    def test_archive_cancelled_from_any_status(self):
        self.new("a")
        self.ok("archive", "a", "--outcome", "cancelled")
        self.assertFalse((self.root / "tasks" / "a").exists())
        self.assertIn("outcome: cancelled\n",
                      (self.archived("a") / "README.md").read_text(encoding="utf-8"))
        self.assertEqual(self.rows(), [])
        self.assertIn("a\tcancelled", self.ok("archived").stdout)

    def test_commit_archive_includes_wiki(self):
        self.solve("a")
        page = self.root / "llm-wiki" / "wiki" / "page.md"
        page.parent.mkdir(parents=True)
        page.write_text("learned", encoding="utf-8")
        self.ok("commit-archive", "a")
        self.assertEqual(git(self.root, "log", "-1", "--format=%s").strip(), "task: archive a")
        files = git(self.root, "ls-files").splitlines()
        self.assertIn("llm-wiki/wiki/page.md", files)
        self.assertIn("llm-wiki/raw/tasks/a/README.md", files)
        self.assertNotIn("tasks/a/README.md", files)
        self.assertEqual(git(self.root, "status", "--porcelain"), "")

    def test_commit_archive_requires_an_archived_task(self):
        self.new("a")
        self.refused("commit-archive", "a")

    def test_restore(self):
        self.solve("a")
        self.new("urgent", "high")
        out = self.ok("restore", "a").stdout
        self.assertIn("WARNING: higher-priority task not finished: urgent (high, todo)", out)
        self.assertFalse(self.archived("a").exists())
        self.assertIn("status: in progress\n", self.text("a"))
        self.assertNotIn("outcome:", self.text("a"))
        self.assertIn("|[a](a/README.md)|medium|in progress||", self.rows())

    def test_restore_refuses_to_overwrite(self):
        self.solve("a")
        (self.root / "tasks" / "a").mkdir()
        self.refused("restore", "a")
        self.assertTrue((self.archived("a") / "README.md").is_file())


if __name__ == "__main__":
    unittest.main()
