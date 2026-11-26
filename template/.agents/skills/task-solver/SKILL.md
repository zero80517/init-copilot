---
name: task-solver
description: Use when working on or resuming an existing task
---

# Task solver

Solve one task, and keep its folder complete enough that **a new session, in another harness, can continue from the folder alone**. Creating the task and changing its status belong to `task-manager`.

## The task folder

| Path | Content |
|---|---|
| `README.md` | metadata (leave the frontmatter to `task-manager`), then the sections below |
| `source/tracker/` | fetched tracker material, owned by `tracker-connector` |
| `source/input/` | material the user gave you |
| `plan/<project>.md` | the work needed in each project |
| `adr/` | decisions about several projects, or only about this task |

| README section | Content |
|---|---|
| Overview | what is being achieved |
| Current state | what is true now: done, not done, branches and worktrees with their paths, blockers |
| Next step | the one concrete thing to do next |
| Decisions | choices made, with reasons |
| Log | dated lines of what was done and what changed |

Update these **as you work**, not at the end: a session can stop at any moment. Record results and decisions, not the conversation: no chat transcripts and no lists of the user's questions and answers.

## Resuming

**Before any work on a task that is not `in progress`** (`todo`, `stalled` or `done`), have `task-manager` run `start NAME`, and pass on any warning it prints. Otherwise the table is wrong and the priority warning never appears.

Read the task folder first and rely on nothing from an earlier session. For a tracker task, have `tracker-connector` check for changes. Check that the recorded state is still true (branches, files) before building on it. Then continue from Next step.

## From a tracker item to a feature

1. Read everything in `source/`, including attachments. Read each project involved, as the root instructions say.
2. Write the Overview: the whole feature at a high level, with a Mermaid diagram.
3. For each project involved, write `plan/<project>.md`: what must be done there to deliver the whole feature.
4. Ask the user for their own thoughts and work them in.
5. Offer to have the result grilled. The user may run `grill-with-docs` for this.
6. Wait for the user to approve the plan.
7. Implement.

A task without a tracker item uses only the steps it needs; the diagram and grilling are optional.

## Project knowledge and decisions

- A decision about one project: use `llm-wiki` to record it as that project's ADR.
- A decision about several projects, or only this task: write it in the task's `adr/`.
- A project's terms, and other lasting facts about it: use `llm-wiki`.

None of these go into the project's folder, even when another tool or instruction would put them there.

## Worktrees

Before changing code in a git project, check the task for a recorded choice. If there is none, ask whether to use a new worktree next to the project (recommended) or the current checkout. Record the choice, the path and the branch in Current state.

## Images

Read images directly. If you cannot, say which image you could not read and ask for its content. Do not guess what it shows.

## Finishing

When your work is ready, say what you did and how you checked it, and ask for approval. If it now waits for review or an answer, or neither you nor the user can continue, record why and have `task-manager` mark it stalled. Approval and archiving go through `task-manager`.
