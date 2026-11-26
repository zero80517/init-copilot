"""Install a Copilot from this copy of init-copilot, or update one with it.

Nothing about where this copy came from is written into a Copilot.
"""
import argparse
import difflib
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
    # The Copilot tracks everything, so the user's global ignore rules must not apply here.
    # git skips an ignore file that does not exist.
    git(target, "config", "core.excludesFile", ".git/info/no-global-ignore")
    link(target)
    git(target, "add", "-A")
    git(target, "commit", "-q", "-m", f"copilot: install {version}")
    print(f"installed init-copilot {version} into {target}")


def read_manifest(target):
    try:
        manifest = json.loads((target / MANIFEST).read_text(encoding="utf-8"))
        manifest["version"], manifest["files"]
    except (FileNotFoundError, NotADirectoryError):
        raise Refused(f"{target} is not a Copilot: it has no {MANIFEST.as_posix()}")
    except (ValueError, KeyError, TypeError):
        raise Refused(f"{MANIFEST.as_posix()} is damaged; restore it from git")
    return manifest


def version_key(version):
    try:
        return tuple(int(part) for part in version.split("."))
    except ValueError:
        raise Refused(f"not a version number: {version!r}")


def migrations_between(old, new):
    folder = SOURCE / "migrations"
    if not folder.is_dir():
        return []
    found = [p for p in folder.glob("*.md") if p.name != "README.md"]
    wanted = [p for p in found if version_key(old) < version_key(p.stem) <= version_key(new)]
    return [f"migrations/{p.name}" for p in sorted(wanted, key=lambda p: version_key(p.stem))]


def difference(path, current, incoming):
    """How the user's file would change if the source's version were taken."""
    texts = []
    for data in (current, incoming):
        try:
            texts.append([] if data is None
                         else normalized(data).decode("utf-8").splitlines(keepends=True))
        except UnicodeDecodeError:
            return "binary files differ"
    lines = difflib.unified_diff(
        *texts,
        fromfile=f"yours/{path}" if current is not None else "yours (deleted)",
        tofile=f"new/{path}" if incoming is not None else "new (removed)")
    return "".join(line if line.endswith("\n") else line + "\n" for line in lines)


def compare(target):
    """Sort every supplied file into what an update from this source would do to it."""
    manifest = read_manifest(target)
    version = source_version()
    if version_key(version) < version_key(manifest["version"]):
        raise Refused(f"this source ({version}) is older than the Copilot ({manifest['version']})")
    recorded = manifest["files"]
    supplied = files_in(SOURCE / "template")
    plan = {
        "from": manifest["version"], "to": version,
        "add": [], "replace": [], "delete": [], "kept": [], "conflicts": [],
        "migrations": migrations_between(manifest["version"], version),
    }
    for path in sorted(set(recorded) | set(supplied)):
        local = target / path
        current = local.read_bytes() if local.is_file() else None
        incoming = supplied[path].read_bytes() if path in supplied else None
        base = recorded.get(path)
        cur = digest(current) if current is not None else None
        new = digest(incoming) if incoming is not None else None
        if cur == new and not (local.exists() and current is None):
            continue
        if base is not None and new == base:
            plan["kept"].append(path)
        elif base is None and cur is None and not local.exists():
            plan["add"].append(path)
        elif base is not None and cur == base:
            plan["replace" if new is not None else "delete"].append(path)
        else:
            plan["conflicts"].append({"path": path, "diff": difference(path, current, incoming)})
    return plan, manifest, supplied


def update_plan(args):
    plan = compare(args.target.resolve())[0]
    print(json.dumps(plan, indent=2, ensure_ascii=False))


def update_apply(args):
    target = args.target.resolve()
    plan, manifest, supplied = compare(target)
    resuming = "updating_to" in manifest
    take, keep = set(args.take), set(args.keep)
    conflicts = {c["path"] for c in plan["conflicts"]}
    if take & keep:
        raise Refused(f"both take and keep given for: {', '.join(sorted(take & keep))}")
    unresolved = conflicts - take - keep
    if unresolved:
        raise Refused(f"choose --take or --keep for: {', '.join(sorted(unresolved))}")
    # A rerun may repeat choices that the earlier run already carried out.
    known = conflicts | (set(manifest["files"]) | set(supplied) if resuming else set())
    if (take | keep) - known:
        raise Refused(f"not a conflict: {', '.join(sorted((take | keep) - known))}")
    if not resuming and git(target, "status", "--porcelain").strip():
        raise Refused("the Copilot has uncommitted changes; commit them first")

    # Mark the update as started before touching anything, so a rerun can finish it.
    manifest["updating_to"] = plan["to"]
    write_manifest(target, manifest)

    for path in plan["add"] + plan["replace"] + plan["delete"] + sorted(conflicts & take):
        local = target / path
        if path in supplied:
            write_bytes(local, normalized(supplied[path].read_bytes()))
        elif local.is_file():
            local.unlink()
            remove_empty_parents(local, target / ".agents" / "skills")

    # The new base is always what the source ships, including for files the user kept.
    manifest["files"] = {path: digest(file.read_bytes()) for path, file in supplied.items()}
    write_manifest(target, manifest)
    print(f"applied {plan['to']}; carry out the migrations, then run update-finish")
    for migration in plan["migrations"]:
        print(migration)


def remove_empty_parents(path, stop):
    parent = path.parent
    while stop in parent.parents and not any(parent.iterdir()):
        parent.rmdir()
        parent = parent.parent


def update_finish(args):
    target = args.target.resolve()
    manifest = read_manifest(target)
    version = source_version()
    if manifest.get("updating_to") != version:
        raise Refused(f"no update to {version} is in progress; run update-apply first")
    require_git_identity()
    link(target)
    before = dict(manifest)
    manifest["version"] = manifest.pop("updating_to")
    write_manifest(target, manifest)
    try:
        git(target, "add", "-A")
        if git(target, "status", "--porcelain").strip():
            git(target, "commit", "-q", "-m", f"copilot: update to {version}")
    except Refused:
        write_manifest(target, before)
        raise
    print(f"the Copilot is at {version}")


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(1, f"{self.prog}: {message}\n")


def build_parser():
    parser = Parser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("install", help="create a new Copilot")
    new.add_argument("--target", required=True, type=Path, help="a new or empty folder")
    new.set_defaults(method=install)

    for name, method, text in (
        ("update-plan", update_plan, "show what an update would do; changes nothing"),
        ("update-apply", update_apply, "update the supplied files"),
        ("update-finish", update_finish, "record the new version and commit"),
    ):
        command = commands.add_parser(name, help=text)
        command.add_argument("--target", required=True, type=Path, help="the Copilot folder")
        command.set_defaults(method=method)
        if method is update_apply:
            for choice in ("--take", "--keep"):
                command.add_argument(choice, action="append", default=[], metavar="PATH")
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
