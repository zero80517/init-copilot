import tempfile
import unittest
from pathlib import Path

from test_install import REPO, run

CHANGES = REPO / "template" / ".agents" / "skills" / "tracker-connector" / "scripts" / "changes.py"


class ChangesTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.old = Path(tmp.name) / "старый fetch"
        self.new = Path(tmp.name) / "новый fetch"
        for folder in (self.old, self.new):
            self.write(folder, "item.md", "title\nописание\n")

    def write(self, folder, name, data):
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))

    def changes(self):
        return run(CHANGES, str(self.old), str(self.new))

    def output(self):
        result = self.changes()
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_no_changes(self):
        self.assertEqual(self.output(), "no changes\n")

    def test_line_endings_are_not_changes(self):
        self.write(self.old, "item.md", "title\r\nописание\r\n")
        self.assertEqual(self.output(), "no changes\n")

    def test_added_changed_removed(self):
        self.write(self.old, "gone.md", "x\n")
        self.write(self.new, "attachments/new.txt", "x\n")
        self.write(self.new, "item.md", "title\nновое описание\n")
        out = self.output()
        self.assertIn("added attachments/new.txt\n", out)
        self.assertIn("removed gone.md\n", out)
        self.assertIn("changed item.md\n", out)
        self.assertIn("-описание", out)
        self.assertIn("+новое описание", out)

    def test_binary_attachment_has_no_diff(self):
        self.write(self.old, "attachments/a.png", b"\x89PNG\x00\xff1")
        self.write(self.new, "attachments/a.png", b"\x89PNG\x00\xff2")
        self.assertEqual(self.output(), "changed attachments/a.png\n")

    def test_first_fetch_without_old_folder(self):
        for path in self.old.iterdir():
            path.unlink()
        self.old.rmdir()
        self.assertEqual(self.output(), "added item.md\n")

    def test_incomplete_new_fetch_is_error(self):
        self.assertTrue(CHANGES.is_file(), "changes.py is missing")
        (self.new / "item.md").unlink()
        result = self.changes()
        self.assertEqual(result.returncode, 1)
        self.assertIn("item.md", result.stderr)
        self.assertNotIn("removed", result.stdout)


if __name__ == "__main__":
    unittest.main()
