"""The only writer of task state and of the task table.

The frontmatter of tasks/<name>/README.md is the source of truth.
tasks/README.md is generated from it.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

STATUSES = ("todo", "in progress", "stalled", "done")
PRIORITIES = ("high", "medium", "low")
OPEN_STATUSES = ("todo", "in progress")
KEYS = ("status", "priority", "updated", "commentary", "tracker", "projects", "previous", "outcome")
RESERVED = {"con", "prn", "aux", "nul"} | {f"{p}{n}" for p in ("com", "lpt") for n in range(1, 10)}
BODY = """
# {name}

## Overview

## Current state

## Next step

## Decisions

## Log
"""


class Refused(Exception):
    """An operation that must not happen; the message tells the agent why."""


class BrokenTask(Exception):
    """A task README that cannot be read. It is reported and never rewritten."""


def write_text(path, text):
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_bytes(text.encode("utf-8"))
    os.replace(temporary, path)


def parse_time(value):
    moment = datetime.fromisoformat(value)
    if moment.tzinfo is None:
        raise ValueError("no UTC offset")
    return moment


def parse(text):
    """Split a task README into its frontmatter fields and its untouched body."""
    lines = text.split("\n")
    if lines[0].rstrip("\r") != "---":
        raise BrokenTask("does not start with a --- line")
    fields = {}
    for number, raw in enumerate(lines[1:], start=1):
        line = raw.rstrip("\r")
        if line == "---":
            return fields, "\n".join(lines[number + 1:])
        if not line.strip():
            continue
        key, colon, value = line.partition(":")
        if not colon:
            raise BrokenTask(f"line {number + 1} is not 'key: value'")
        value = value.strip()
        if value.startswith('"'):
            try:
                value = json.loads(value)
            except ValueError:
                raise BrokenTask(f"line {number + 1} has a badly quoted value")
        fields[key.strip()] = value
    raise BrokenTask("the closing --- line is missing")


def render_value(value):
    if value.startswith('"') or value != value.strip() or "\n" in value or "\r" in value:
        return json.dumps(value, ensure_ascii=False)
    return value


def render(fields, body):
    ordered = [k for k in KEYS if k in fields] + [k for k in fields if k not in KEYS]
    head = "".join(f"{k}: {render_value(fields[k])}".rstrip() + "\n" for k in ordered)
    return f"---\n{head}---\n{body}"


class Copilot:
    def __init__(self, root, now):
        self.root = root
        self.now = now
        self.tasks = root / "tasks"
        self.archive = root / "llm-wiki" / "raw" / "tasks"

    # Reading

    def read(self, folder):
        try:
            text = (folder / "README.md").read_bytes().decode("utf-8-sig")
        except FileNotFoundError:
            raise BrokenTask("has no README.md")
        except UnicodeDecodeError:
            raise BrokenTask("is not UTF-8")
        fields, body = parse(text)
        if fields.get("status") not in STATUSES:
            raise BrokenTask(f"status must be one of: {', '.join(STATUSES)}")
        if fields.get("priority") not in PRIORITIES:
            raise BrokenTask(f"priority must be one of: {', '.join(PRIORITIES)}")
        try:
            parse_time(fields.get("updated", ""))
        except ValueError:
            raise BrokenTask("updated must be an ISO 8601 time with a UTC offset")
        return fields, body

    def scan(self):
        """Return ({name: (fields, body)}, {name: reason}) for the active tasks."""
        good, broken = {}, {}
        if self.tasks.is_dir():
            for folder in sorted(self.tasks.iterdir()):
                if not folder.is_dir() or folder.name.startswith("."):
                    continue
                try:
                    good[folder.name] = self.read(folder)
                except BrokenTask as problem:
                    broken[folder.name] = str(problem)
        return good, broken

    def folder(self, name):
        check_name(name)
        folder = self.tasks / name
        if not folder.is_dir():
            raise Refused(f"no active task named {name}")
        return folder

    def load(self, name):
        try:
            return self.read(self.folder(name))
        except BrokenTask as problem:
            raise Refused(f"tasks/{name}/README.md {problem}; fix it first")

    # Writing

    def save(self, name, fields, body, touched=True):
        if touched:
            fields["updated"] = self.now.isoformat()
        write_text(self.tasks / name / "README.md", render(fields, body))

    def table(self):
        good, broken = self.scan()
        rank = {p: i for i, p in enumerate(PRIORITIES)}
        rows = [
            row(name, f["priority"], f["status"], f.get("commentary", ""))
            for name, (f, _) in sorted(
                good.items(), key=lambda item: (rank[item[1][0]["priority"]], item[0].casefold()))
        ]
        rows += [row(name, "", "unreadable", reason) for name, reason in broken.items()]
        return (
            "# Tasks\n\n"
            "> Generated by tasks.py. Do not edit.\n\n"
            "|Task|Priority|Status|Commentary|\n"
            "|---|---|---|---|\n" + "".join(rows)
        )

    def write_table(self):
        self.tasks.mkdir(parents=True, exist_ok=True)
        path = self.tasks / "README.md"
        text = self.table()
        if not path.exists() or path.read_bytes().decode("utf-8").replace("\r\n", "\n") != text:
            write_text(path, text)
        return text

    def git(self, *args):
        result = subprocess.run(
            ["git", "-C", str(self.root), *args], capture_output=True, encoding="utf-8")
        if result.returncode != 0:
            raise OSError((result.stderr or result.stdout).strip())

    def commit(self, message, paths):
        """Commit only these paths, leaving anything else the user staged alone."""
        try:
            if not (self.root / ".git").exists():
                raise OSError(f"{self.root} is not a git repository")
            self.git("add", "-A", "--", *paths)
            self.git("commit", "-q", "-m", message, "--", *paths)
        except OSError as problem:
            raise Refused(f"the files are in place, but the commit failed: {problem}")

    # Commands

    def warn_about_priority(self, name, priority):
        good, _ = self.scan()
        higher = PRIORITIES[:PRIORITIES.index(priority)]
        for other, (fields, _) in good.items():
            if other != name and fields["priority"] in higher and fields["status"] in OPEN_STATUSES:
                print(f"WARNING: higher-priority task not finished: "
                      f"{other} ({fields['priority']}, {fields['status']})")

    def create(self, args):
        name = args.name
        check_name(name)
        taken = self.taken_names()
        if name.casefold() in taken:
            number = 2
            while f"{name}-{number}".casefold() in taken:
                number += 1
            raise Refused(f"the name {name} is already used; {name}-{number} is free")
        source = Path(args.source) if args.source else None
        if source and not source.is_dir():
            raise Refused(f"--source is not a folder: {source}")
        folder = self.tasks / name
        for sub in ("source/tracker", "source/input", "plan", "adr"):
            (folder / sub).mkdir(parents=True)
        if source:
            shutil.copytree(source, folder / "source" / "tracker", dirs_exist_ok=True)
        fields = {"status": "todo", "priority": args.priority, "commentary": ""}
        for key in ("tracker", "previous"):
            if getattr(args, key):
                fields[key] = getattr(args, key)
        if args.projects:
            fields["projects"] = project_list(args.projects)
        self.save(name, fields, BODY.format(name=name))
        self.write_table()
        print(f"created tasks/{name}")
        self.commit(f"task: create {name}", [f"tasks/{name}", "tasks/README.md"])

    def taken_names(self):
        return {
            entry.name.casefold()
            for parent in (self.tasks, self.archive) if parent.is_dir()
            for entry in parent.iterdir()
        }

    def start(self, args):
        fields, body = self.load(args.name)
        fields.update(status="in progress", commentary="")
        self.save(args.name, fields, body)
        self.write_table()
        print(f"{args.name}: in progress")
        self.warn_about_priority(args.name, fields["priority"])

    def set(self, args):
        if all(v is None for v in (args.status, args.priority, args.commentary, args.projects)):
            raise Refused("nothing to set")
        fields, body = self.load(args.name)
        old_status = fields["status"]
        if args.priority:
            fields["priority"] = args.priority
        if args.projects is not None:
            fields["projects"] = project_list(args.projects)
        if args.status:
            fields["status"] = args.status
            if old_status == "stalled" and args.status != "stalled":
                fields["commentary"] = ""
        if args.commentary is not None:
            fields["commentary"] = args.commentary
        if fields["status"] == "stalled" and not fields.get("commentary", "").strip():
            raise Refused("a stalled task needs --commentary saying what happened")
        self.save(args.name, fields, body)
        self.write_table()
        print(f"{args.name}: {fields['status']}, {fields['priority']}")
        if args.status == "in progress" and old_status != "in progress":
            self.warn_about_priority(args.name, fields["priority"])

    def touch(self, args):
        fields, body = self.load(args.name)
        self.save(args.name, fields, body)
        self.write_table()
        print(f"{args.name}: updated {fields['updated']}")

    def stall_inactive(self):
        for name, (fields, body) in self.scan()[0].items():
            if fields["status"] != "in progress":
                continue
            if working_time(parse_time(fields["updated"]), self.now) > timedelta(hours=24):
                fields.update(status="stalled", commentary="stopped suddenly")
                self.save(name, fields, body, touched=False)
                print(f"{name}: stalled (stopped suddenly)")

    def check(self, args):
        self.stall_inactive()
        self.write_table()

    def archived_folder(self, name):
        check_name(name)
        folder = self.archive / name
        if not folder.is_dir():
            raise Refused(f"no archived task named {name}")
        return folder

    def move(self, source, destination):
        if destination.exists():
            raise Refused(f"{destination} already exists; nothing was moved")
        destination.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.rename(source, destination)
        except OSError as problem:
            raise Refused(f"could not move {source}: {problem}")

    def archive_task(self, args):
        fields, body = self.load(args.name)
        if args.outcome == "solved" and fields["status"] != "done":
            raise Refused(f"{args.name} is '{fields['status']}'; only a done task is archived as solved")
        destination = self.archive / args.name
        if destination.exists():
            raise Refused(f"{destination} already exists; nothing was moved")
        fields["outcome"] = args.outcome
        self.save(args.name, fields, body)
        self.move(self.tasks / args.name, destination)
        self.write_table()
        print(f"archived to llm-wiki/raw/tasks/{args.name}; "
              f"update the wiki, then run commit-archive {args.name}")

    def commit_archive(self, args):
        self.archived_folder(args.name)
        self.commit(f"task: archive {args.name}", ["tasks", "llm-wiki"])

    def restore(self, args):
        source = self.archived_folder(args.name)
        try:
            fields, body = self.read(source)
        except BrokenTask as problem:
            raise Refused(f"the archived README.md {problem}; fix it first")
        self.move(source, self.tasks / args.name)
        fields.pop("outcome", None)
        fields.update(status="in progress", commentary="")
        self.save(args.name, fields, body)
        self.write_table()
        print(f"{args.name}: restored, in progress")
        self.warn_about_priority(args.name, fields["priority"])

    def archived(self, args):
        if not self.archive.is_dir():
            return
        for folder in sorted(p for p in self.archive.iterdir() if p.is_dir()):
            try:
                outcome = self.read(folder)[0].get("outcome", "")
            except BrokenTask as problem:
                outcome = f"unreadable: {problem}"
            print(f"{folder.name}\t{outcome}")

    def list(self, args):
        self.stall_inactive()
        print(self.write_table(), end="")
        for name, reason in self.scan()[1].items():
            print(f"cannot read tasks/{name}/README.md: {reason}", file=sys.stderr)


def working_time(start, end):
    """Time between two moments, counting only Monday to Friday in end's time zone."""
    moment = start.astimezone(end.tzinfo)
    total = timedelta()
    while moment < end:
        next_day = (moment + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        stop = min(next_day, end)
        if moment.weekday() < 5:
            total += stop - moment
        moment = stop
    return total


def check_name(name):
    if (
        not name
        or any(c.isspace() or ord(c) < 32 or c in '<>:"/\\|?*' for c in name)
        or name.startswith(".")
        or name.endswith(".")
        or name.casefold() == "readme.md"
        or name.split(".")[0].casefold() in RESERVED
    ):
        raise Refused(
            f"bad task name {name!r}: use dashes instead of spaces, no <>:\"/\\|?*, "
            "no leading or trailing dot, and no reserved name")


def project_list(value):
    return ", ".join(part.strip() for part in value.split(",") if part.strip())


def row(name, priority, status, commentary):
    label = name.replace("[", "\\[").replace("]", "\\]")
    target = name
    for char in "%()#":
        target = target.replace(char, f"%{ord(char):02X}")
    commentary = " ".join(commentary.split()).replace("|", "\\|")
    return f"|[{label}]({target}/README.md)|{priority}|{status}|{commentary}|\n"


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(1, f"{self.prog}: {message}\n")


def build_parser():
    parser = Parser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."), help="the Copilot folder")
    parser.add_argument("--now", help="ISO 8601 time with offset; for tests")
    commands = parser.add_subparsers(dest="command", required=True)

    create = commands.add_parser("create", help="create a task and commit it")
    create.add_argument("name")
    create.add_argument("--priority", required=True, choices=PRIORITIES)
    create.add_argument("--tracker", help="tracker item ID")
    create.add_argument("--projects", help="comma-separated project names")
    create.add_argument("--previous", help="path of the archived task this one follows")
    create.add_argument("--source", help="folder of fetched tracker material")

    commands.add_parser("start", help="start or resume a task").add_argument("name")

    change = commands.add_parser("set", help="change a task's fields")
    change.add_argument("name")
    change.add_argument("--status", choices=STATUSES)
    change.add_argument("--priority", choices=PRIORITIES)
    change.add_argument("--commentary")
    change.add_argument("--projects")

    commands.add_parser("touch", help="record activity on a task").add_argument("name")
    commands.add_parser("list", help="check inactivity and show the task table")
    commands.add_parser("check", help="mark inactive tasks as stalled")

    archive = commands.add_parser("archive", help="move a task into the LLM wiki's raw folder")
    archive.add_argument("name")
    archive.add_argument("--outcome", required=True, choices=("solved", "cancelled"))
    archive.set_defaults(method="archive_task")

    commands.add_parser(
        "commit-archive", help="commit an archived task and the wiki update").add_argument("name")
    commands.add_parser("restore", help="take a task out of the archive").add_argument("name")
    commands.add_parser("archived", help="list archived tasks")
    return parser


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    args = build_parser().parse_args()
    try:
        try:
            now = parse_time(args.now) if args.now else datetime.now().astimezone()
        except ValueError as problem:
            raise Refused(f"bad --now: {problem}")
        copilot = Copilot(args.root.resolve(), now.replace(microsecond=0))
        method = getattr(args, "method", args.command.replace("-", "_"))
        getattr(copilot, method)(args)
    except Refused as problem:
        print(problem, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
