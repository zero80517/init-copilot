"""Make .claude/skills point to .agents/skills, or check that it does.

A directory junction on Windows (no admin rights needed), a relative symlink
elsewhere.
"""
import argparse
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

EXCLUDE_LINE = "/.claude/skills"


def fail(message):
    print(message, file=sys.stderr)
    sys.exit(1)


def is_link(path):
    """True for a symlink or a Windows junction, even a broken one."""
    try:
        info = os.lstat(path)
    except FileNotFoundError:
        return False
    if stat.S_ISLNK(info.st_mode):
        return True
    reparse = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    return bool(getattr(info, "st_file_attributes", 0) & reparse)


def remove_link(path):
    # Never delete recursively: that would erase the skills behind the link.
    try:
        os.rmdir(path)
    except OSError:
        os.unlink(path)


def contents(folder):
    """{relative path: content} of a folder, or None if it holds a link."""
    found = {}
    for parent, folders, files in os.walk(folder):
        if any(is_link(os.path.join(parent, name)) for name in folders + files):
            return None
        folders[:] = [name for name in folders if name != "__pycache__"]
        for name in files:
            path = Path(parent) / name
            found[path.relative_to(folder).as_posix()] = path.read_bytes().replace(b"\r\n", b"\n")
    return found


def difference_from_skills(copy, skills):
    """None when `copy` only repeats `skills`; otherwise what sets it apart."""
    copied, original = contents(copy), contents(skills)
    if copied is None:
        return "it contains a link"
    differing = sorted(name for name, data in copied.items() if original.get(name) != data)
    return f"{differing[0]} is not the same in .agents/skills" if differing else None


def points_to_skills(root):
    link = root / ".claude" / "skills"
    target = root / ".agents" / "skills"
    try:
        return is_link(link) and os.path.samefile(link, target)
    except OSError:
        return False


def exclude_from_git(root):
    if not (root / ".git").exists():
        return
    git_path = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--git-path", "info/exclude"],
        capture_output=True, encoding="utf-8",
    )
    if git_path.returncode != 0:
        fail("git could not locate info/exclude: " + git_path.stderr.strip())
    exclude = root / git_path.stdout.strip()
    text = exclude.read_text(encoding="utf-8") if exclude.exists() else ""
    if EXCLUDE_LINE in text.splitlines():
        return
    if text and not text.endswith("\n"):
        text += "\n"
    exclude.parent.mkdir(parents=True, exist_ok=True)
    exclude.write_bytes((text + EXCLUDE_LINE + "\n").encode("utf-8"))


def create(root):
    target = root / ".agents" / "skills"
    if not target.is_dir():
        fail(f"no skills folder: {target}")
    link = root / ".claude" / "skills"
    if not points_to_skills(root):
        if is_link(link):
            remove_link(link)
        elif link.is_dir():
            # Copying a Copilot can turn the link into a real folder of copies.
            different = difference_from_skills(link, target)
            if different:
                fail(f"refusing to replace {link}: {different}. "
                     "Move that folder out of .claude, then run this again")
            shutil.rmtree(link)
        elif os.path.lexists(link):
            fail(f"refusing to replace {link}: it is a file; move it first")
        link.parent.mkdir(parents=True, exist_ok=True)
        if os.name == "nt":
            # Relative paths with cwd=root keep characters such as & away from cmd.exe.
            made = subprocess.run(
                ["cmd", "/c", "mklink", "/J", r".claude\skills", r".agents\skills"],
                cwd=str(root), capture_output=True,
            )
            if made.returncode != 0:
                fail("mklink failed: " + made.stderr.decode(errors="replace").strip())
        else:
            os.symlink(os.path.join("..", ".agents", "skills"), link, target_is_directory=True)
    exclude_from_git(root)
    verify(root)


def verify(root):
    if not points_to_skills(root):
        fail(f"{root / '.claude' / 'skills'} does not point to {root / '.agents' / 'skills'}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["create", "verify"])
    parser.add_argument("--root", required=True, type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    {"create": create, "verify": verify}[args.command](root)
    print("skills link ok")


if __name__ == "__main__":
    main()
