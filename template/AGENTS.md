# Copilot

This folder is the user's Copilot: the workspace from which you help with the projects on their computer. Every session starts here.

Run commands from this folder. `<tasks>` below means `python .agents/skills/task-manager/scripts/tasks.py` (use `python3` where `python` is not Python 3).

## First: are the skills there?

If the skills in the table below are not among your available skills, the skills link is broken, usually because this folder was moved or copied. Before anything else, run `python .agents/skills/copilot-updater/scripts/link.py create --root .`, then tell the user to start a new session. If it refuses, show the user why. Do not delete or relink `.claude/skills` yourself.

## Always

1. Read `config/language.md`. Reply, and write task and wiki documents, in that language.
2. Before answering the first message of a session, run `<tasks> list` and tell the user about any stalled task.
3. When the user gives you a piece of work to do, use the `task-manager` skill before starting it.
4. **End every answer that worked on a task by running `<tasks> touch NAME` for it.** Do this after the work, as the last command, including when you stop to ask a question or the work failed.
5. Before working on a project, read its page in `llm-wiki/wiki/projects/`, then the project's own `AGENTS.md`, `CLAUDE.md` and any instructions the page lists. They may not load automatically from here.
6. Keep what you record about a project in the LLM wiki. Write none of your own documentation into a project. Change a project's documentation only when that is the work the user asked for.
7. Scripts and tools you write go in `tools/`.
8. Commit in this folder only when a task is created or archived, after an update, or when the user asks. Never add a remote or push it.

## Who owns what

Change each kind of data only through its owner.

| Skill | Owns |
|---|---|
| `task-manager` | the task table, status, priority, task names, creating and archiving tasks |
| `task-solver` | the work inside one task folder |
| `tracker-connector` | the external tracker: `tools/tracker/`, its `config/` files, fetching and changes |
| `project-onboarding` | the interview about a project; it stores nothing itself |
| `llm-wiki` | everything in `llm-wiki/` |
| `copilot-updater` | the files that came from init-copilot |
