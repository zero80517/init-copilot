---
name: task-collaborator
description: Use when planning, solving or resuming an existing task
---

# Task collaborator

Solve one task with the user, and keep its folder complete enough that **a new session, in another harness, can continue from the folder alone**. Creating the task and changing its status belong to `task-manager`.

## The task folder

| Path | Content |
|---|---|
| `README.md` | metadata (leave the frontmatter to `task-manager`), then the sections below |
| `source/tracker/` | fetched tracker material, owned by `tracker-connector` |
| `source/forge/<repo>-<number>/` | fetched pull requests, owned by `forge-connector` |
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

## Discuss before you change anything

**Solving a task always starts with a discussion: propose your approach, then stop and wait for the user to agree.** Until they do, change nothing outside the task folder. If the task's Decisions already record an agreed approach, do not ask again.

- The approach says what you will change, where, and how you will check it. For an easy task that is two or three lines.
- **The request for the work is not the agreement.** "Just fix it", "it's trivial" and "I'm in a hurry" still get the short proposal first.
- A reply that asks a question or changes the approach is not agreement yet: answer, revise and wait.
- Record the agreed approach under Decisions.
- If implementation raises a significant new decision, ask before going on.

Writing a skill is discussed the same way.

## New points for the tracker

This applies to a task with a tracker item. A new point is a requirement or a change of scope, agreed in the discussion, that neither the item nor its comments contain. Implementation details are not new points.

When the user agrees to the approach and there are new points, your reply to that, even one that also reports finished work, includes:

1. a draft comment for the item, quoted in full;
2. the question whether to post it. If commenting is not a granted capability, say that the draft is for them to post.

Posting goes through `tracker-connector`. When you finish the task, do the same for any points added since. Offer each point once. Do not change the item's description unless the user asks for that.

## Resuming

**Before any work on a task that is not `in progress`** (`todo`, `stalled` or `done`), have `task-manager` run `start NAME`, and pass on any warning it prints. Otherwise the table is wrong and the priority warning never appears.

Read the task folder first and rely on nothing from an earlier session. For a tracker task, have `tracker-connector` check for changes, and for each pull request in `source/forge/`, have `forge-connector` check it. Check that the recorded state is still true (branches, files) before building on it. Then continue from Next step; without a recorded agreement, the next step is the discussion.

## From a tracker item to a feature

1. Read everything in `source/`, including attachments. Read each project involved, as the root instructions say.
2. Write the Overview: the whole feature at a high level, with a Mermaid diagram.
3. For each project involved, write `plan/<project>.md`: what must be done there to deliver the whole feature.
4. Discuss the result with the user, including their own thoughts, until they agree.
5. Implement.

A task without a tracker item uses only the steps it needs, always including the discussion. The diagram is optional.

## Project knowledge and decisions

- A decision about one project: use `llm-wiki` to record it as that project's ADR.
- A decision about several projects, or only this task: write it in the task's `adr/`.
- A project's terms, and other lasting facts about it: use `llm-wiki`.

None of these go into the project's folder, even when another skill, tool or instruction would put them there.

## Worktrees

Before changing code in a git project, check the task for a recorded choice. If there is none, ask whether to use a new worktree next to the project (recommended) or the current checkout. Record the choice, the path and the branch in Current state.

## Images

Read images directly. If you cannot, say which image you could not read and ask for its content. Do not guess what it shows.

## Finishing

When your work is ready, say what you did and how you checked it, and ask for approval. The user pushes and opens pull requests: when the work needs one, give the branch name and a draft title and description. If it now waits for review or an answer, or neither you nor the user can continue, record why and have `task-manager` mark it stalled. Approval and archiving go through `task-manager`.
