"""Show what differs between two fetches of the same tracker item."""
import argparse
import difflib
import sys
from pathlib import Path


def files_in(folder):
    return {p.relative_to(folder).as_posix(): p for p in folder.rglob("*") if p.is_file()}


def as_text(data):
    """The text of a UTF-8 file, or None for a binary one."""
    if b"\x00" in data:
        return None
    try:
        return data.decode("utf-8").replace("\r\n", "\n")
    except UnicodeDecodeError:
        return None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", type=Path, help="the stored fetch; may not exist yet")
    parser.add_argument("new", type=Path, help="the fresh fetch")
    args = parser.parse_args()
    if not (args.new / "item.md").is_file():
        print(f"incomplete fetch: no item.md in {args.new}", file=sys.stderr)
        sys.exit(1)
    old, new = files_in(args.old), files_in(args.new)
    changed = False
    for name in sorted(set(old) | set(new)):
        if name not in old:
            print(f"added {name}")
        elif name not in new:
            print(f"removed {name}")
        else:
            before, after = old[name].read_bytes(), new[name].read_bytes()
            texts = as_text(before), as_text(after)
            if before == after or (texts[0] is not None and texts[0] == texts[1]):
                continue
            print(f"changed {name}")
            if None not in texts:
                for line in difflib.unified_diff(
                        *(t.splitlines() for t in texts), lineterm="", n=2):
                    print(line)
        changed = True
    if not changed:
        print("no changes")


if __name__ == "__main__":
    main()
