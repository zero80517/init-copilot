"""Install a Copilot from this copy of init-copilot.

Nothing about where this copy came from is written into the Copilot.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent
MANIFEST = Path(".copilot") / "manifest.json"
LINK_SCRIPT = Path(".agents/skills/copilot-updater/scripts/link.py")


class Refused(Exception):
    """An operation that must not happen; the message says why."""


def normalized(data):
    return data.replace(b"\r\n", b"\n")


def digest(data):
    return hashlib.sha256(normalized(data)).hexdigest()


def files_in(folder):
    """{posix path relative to folder: path} for every file that belongs in a Copilot."""
    return {
        path.relative_to(folder).as_posix(): path
        for path in sorted(folder.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"
    }


def source_version():
    return (SOURCE / "VERSION").read_text(encoding="utf-8").strip()


def write_bytes(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def write_manifest(target, manifest):
    text = json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    write_bytes(target / MANIFEST, text.encode("utf-8"))


def git(target, *args):
    result = subprocess.run(["git", "-C", str(target), *args], capture_output=True, encoding="utf-8")
    if result.returncode != 0:
        raise Refused(f"git {args[0]} failed: {(result.stderr or result.stdout).strip()}")
    return result.stdout


def link(target):
    result = subprocess.run(
        [sys.executable, str(target / LINK_SCRIPT), "create", "--root", str(target)],
        capture_output=True, encoding="utf-8")
    if result.returncode != 0:
        raise Refused(f"the skills link failed: {result.stderr.strip()}")


def require_git_identity():
    for role in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
        try:
            result = subprocess.run(["git", "var", role], capture_output=True, cwd=str(SOURCE))
        except FileNotFoundError:
            raise Refused("git is not installed")
        if result.returncode != 0:
            raise Refused("git has no user identity; set user.name and user.email first")


def install(args):
    target = args.target.resolve()
    if target == SOURCE or SOURCE in target.parents:
        raise Refused("the Copilot cannot be installed inside the init-copilot source")
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        raise Refused(f"{target} exists and is not an empty folder")
    require_git_identity()
    version = source_version()
    supplied = files_in(SOURCE / "template")
    hashes = {}
    for relative, path in supplied.items():
        data = normalized(path.read_bytes())
        write_bytes(target / relative, data)
        hashes[relative] = digest(data)
    for relative, path in files_in(SOURCE / "seed").items():
        write_bytes(target / relative, normalized(path.read_bytes()))
    write_manifest(target, {"version": version, "files": hashes})
    git(target, "init", "-q")
    # Supplied and generated files stay LF, so their hashes and diffs stay stable.
    git(target, "config", "core.autocrlf", "false")
    link(target)
    git(target, "add", "-A")
    git(target, "commit", "-q", "-m", f"copilot: install {version}")
    print(f"installed init-copilot {version} into {target}")


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(1, f"{self.prog}: {message}\n")


def build_parser():
    parser = Parser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("install", help="create a new Copilot")
    new.add_argument("--target", required=True, type=Path, help="a new or empty folder")
    new.set_defaults(method=install)
    return parser


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    args = build_parser().parse_args()
    try:
        args.method(args)
    except (Refused, OSError) as problem:
        print(problem, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
