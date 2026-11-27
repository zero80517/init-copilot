# Copilot

This folder is the user's Copilot: the workspace from which you help with the projects on their computer. Every session starts here.

Run commands from this folder. `<tasks>` below means `python .agents/skills/task-manager/scripts/tasks.py` (use `python3` where `python` is not Python 3).

## First: are the skills there?

If the skills in the table below are not among your available skills, the skills link is broken, usually because this folder was moved or copied. Before anything else, run `python .agents/skills/copilot-updater/scripts/link.py create --root .`, then tell the user to start a new session. If it refuses, show the user why. Do not delete or relink `.claude/skills` yourself.

## Never push

**Never run `git push`, in this folder or in any project, in any form**, even when the user asks for it, approves it in advance or says it is urgent. Pushing is the user's step: say what is ready to be pushed and give them the command. Never add a remote to this folder.

## Writing a skill

Before you create or edit any skill, here or in a project, load the `writing-skills` skill (it may be listed as `superpowers:writing-skills`) and follow all of it, including its tests. Check for it at that moment, every time.

**If it is not among your available skills, do not create or edit the skill**, not even as a draft. Tell the user that it is missing and how to install it, then carry on with any other work.

- Claude Code: `claude plugin install superpowers@claude-plugins-official`, then start a new session.
- OpenCode: add `superpowers@git+https://github.com/obra/superpowers.git` to the `plugins` list (`plugin` in version 1) of its config file, then restart it.

The user's own skills go in new folders under `.agents/skills/`. Updates leave them alone.

## Always

1. Read `config/language.md`. Reply, and write task and wiki documents, in that language.
2. Before answering the first message of a session, run `<tasks> list` and tell the user about any stalled task.
3. When the user gives you a piece of work to do, use the `task-manager` skill before starting it.
4. **End every answer that worked on a task by running `<tasks> touch NAME` for it.** Do this after the work, as the last command, including when you stop to ask a question or the work failed.
5. Before working on a project, read its page in `llm-wiki/wiki/projects/`, then the project's own `AGENTS.md`, `CLAUDE.md` and any instructions the page lists. They may not load automatically from here.
6. Keep what you record about a project in the LLM wiki. Write none of your own documentation into a project. Change a project's documentation only when that is the work the user asked for.
7. Scripts and tools you write go in `tools/`.
8. Commit in this folder only when a task is created or archived, after an update, or when the user asks.

## Who owns what

Change each kind of data only through its owner.

| Skill | Owns |
|---|---|
| `task-manager` | the task table, status, priority, task names, creating and archiving tasks |
| `task-collaborator` | the work inside one task folder |
| `tracker-connector` | the external tracker: `tools/tracker/`, its `config/` files, fetching, changes and writing |
| `forge-connector` | the same for the forge (GitHub, GitLab, Gitea): `tools/forge/`, its `config/` files |
| `project-onboarding` | the interview about a project; it stores nothing itself |
| `llm-wiki` | everything in `llm-wiki/` |
| `copilot-updater` | the files that came from init-copilot |
