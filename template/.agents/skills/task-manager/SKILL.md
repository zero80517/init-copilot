---
name: task-manager
description: Use when the user gives a piece of work to do, asks about tasks, priorities or status, approves or cancels a task, or asks for more work on a finished one
---

# Task manager

Task state lives in the frontmatter of `tasks/<name>/README.md`, and `tasks/README.md` is generated from it. Change both only with `tasks.py`; never edit the frontmatter or the table by hand.

`<tasks>` is `python .agents/skills/task-manager/scripts/tasks.py`, run from the Copilot folder.

## Is it a task?

A task is a piece of work the user asks for: "solve #6444", "generate new cards". A passing question ("what does this error mean?") is not one. If you cannot tell, ask.

One request is one task. Problems you meet while solving it, and its steps, are part of it, not new tasks.

## Commands

| Need | Command |
|---|---|
| Show tasks; mark inactive ones stalled | `<tasks> list` |
| New task | `<tasks> create NAME --priority high\|medium\|low [--tracker ID] [--projects a,b] [--source DIR] [--previous PATH]` |
| Start or resume | `<tasks> start NAME` |
| Change fields | `<tasks> set NAME [--status S] [--priority P] [--commentary TEXT] [--projects a,b]` |
| Record activity | `<tasks> touch NAME` |
| Archive | `<tasks> archive NAME --outcome solved\|cancelled`, later `<tasks> commit-archive NAME` |
| Find and restore | `<tasks> archived`, `<tasks> restore NAME` |

## New task

1. Read `config/naming.md` and name the task by that scheme. `config/tracker.md` says how tracker items map to tasks.
2. If the user did not give a priority, ask.
3. For a tracker item, have `tracker-connector` fetch it into a temporary folder first, then pass that folder as `--source`.
4. `create`, then `start` when work begins. Work inside the folder belongs to `task-collaborator`.

`create` commits by itself. If it reports that the commit failed, the task exists: fix the git problem and commit it, and do not create it again.

When `start`, `set` or `restore` prints a `WARNING` about a higher-priority task, tell the user once, then carry on with what they asked.

## Statuses

| Status | Meaning |
|---|---|
| `todo` | not started |
| `in progress` | being worked on |
| `stalled` | cannot or did not continue |
| `done` | the user approved the result |

Set `stalled`, with a commentary saying what happened, when the work waits for review, an answer or another person, or when the user or you cannot continue it.

`list` itself marks an `in progress` task "stopped suddenly" after more than one working day without activity.

## Completing a task

**`done` needs the user's explicit approval of the result.** Finished work, passing tests and your own judgment are not approval. A reply that also asks for something more ("looks good, but check the edge case") is not approval: do what was asked, then ask whether the task is approved. When your work is ready and you are waiting for that answer, say so and leave the task open.

After approval, in this order:

1. `<tasks> set NAME --status done`
2. `<tasks> archive NAME --outcome solved`
3. Use `llm-wiki` to ingest `llm-wiki/raw/tasks/NAME/`
4. `<tasks> commit-archive NAME`

To cancel, which the user must also ask for, skip step 1 and use `--outcome cancelled`.

## More work on an archived task

Archived tasks are not in the table. When asked for more work on one, **ask whether to take it out of the archive**.

- Yes: `restore NAME`, then tell `llm-wiki` it was restored.
- No: create a new task with `--previous llm-wiki/raw/tasks/NAME`. If the name is taken, `create` suggests a free one.
