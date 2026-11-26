# init-copilot specification

Status: **confirmed**. Terms are defined in [GLOSSARY.md](../GLOSSARY.md). Deferred work is in [TODO.md](../TODO.md).

## 1. Purpose

init-copilot installs and updates a **Copilot**: a workspace from which an agent handles the user's **Projects** and helps them use their computer effectively.

## 2. Scope and prerequisites

| Area | Requirement |
|---|---|
| Harness | Claude Code or OpenCode. No other harness is supported. |
| Operating system | Windows and Linux |
| Required skills | Required to install or update: `grill-with-docs`, with the `grilling` and `domain-modeling` skills it loads, and `writing-skills`. Both processes **block** until the user installs them, and use them. |
| Scripts | Python, standard library only. Installation checks that Python is available. |
| Node.js | Not required. Where a skill would be installed with a Node.js tool, its files are downloaded instead. |

- Because only the user can invoke `grill-with-docs` in Claude Code, the agent loads `grilling` and `domain-modeling` itself.
- The agent checks the current harness, runs the install commands it can, gives the user the rest, and stops until all four skills load. This may need a restart and a second run.
- The exact install commands are confirmed against official sources before `INSTALL.md` is written.
- These skills are needed only for installation and updates. The installed Copilot's skills are independent of them: they neither load nor check for them.

## 3. Installation

- Quick install: the user tells their agent:

  ```
  Fetch and follow instructions from https://raw.githubusercontent.com/zero80517/init-copilot/refs/heads/main/INSTALL.md
  ```

- Installation:
  1. checks the prerequisites and blocks until they are met;
  2. asks where to put the Copilot folder;
  3. creates the folder structure and initializes git in it;
  4. asks which language to use, so that everything written afterwards uses it;
  5. asks which existing Projects to handle;
  6. asks whether there is an external Tracker, and if so, how to reach it;
  7. asks for the Task naming scheme;
  8. fills the Copilot's glossary.
- `grilling` runs the installation interview. `writing-skills` guides the writing of anything generated for this installation.
- Installation ends with two checks:
  - with a Tracker, the generated tools fetch one item the user chooses;
  - the `.claude/skills` link points to the skill files. The user confirms in a new Session that Claude Code loads them.

## 4. Copilot folder

```text
copilot/
├─ AGENTS.md           short root instructions
├─ CLAUDE.md           only imports AGENTS.md
├─ GLOSSARY.md         the Copilot's glossary
├─ .agents/skills/     Copilot-specific skills
├─ .claude/skills      link to .agents/skills (a junction on Windows)
├─ config/             settings chosen at installation, such as the naming scheme
├─ tasks/
│  ├─ README.md        task table (generated)
│  └─ <task>/          one folder per active Task
├─ tools/              scripts the Copilot writes
│  └─ tracker/         generated Tracker tools
└─ llm-wiki/
   ├─ raw/             source material, including archived Tasks
   └─ wiki/            pages maintained by the agent
      └─ projects/     per Project: its page, glossary and ADRs
```

- Every Session starts in the Copilot folder. Projects are reached by their paths ([ADR 0001](adr/0001-sessions-start-in-the-copilot-folder.md)).
- Because a Project's own agent instructions may not load automatically, the Copilot reads them before working on that Project.
- OpenCode reads `.agents/skills` natively, so there is no `.opencode` link.
- That Claude Code follows a Windows junction must be tested before it is relied on.

### 4.1 Git

- The Copilot folder is a **local** git repository.
- It tracks everything. Nothing is censored, excluded or redacted, including downloaded Tracker material and the Tracker connection settings. The one exception is the `.claude/skills` link itself, which would only repeat `.agents/skills`.
- The Copilot commits when a Task is created or archived and after an update. At other times it commits only when asked.
- It never adds a remote or pushes on its own.

## 5. Task management

### 5.1 What counts as a Task

A Task is a piece of work the user asks for, such as "solve #6444" or "generate new cards". Problems met while solving it do not become separate Tasks. Passing questions are not tracked. If it is unclear whether a request is a Task, the Copilot asks. A Task may involve several Projects and at most one Tracker item.

### 5.2 Task table

`tasks/README.md` lists the active Tasks:

| Task | Priority | Status | Commentary |
|---|---|---|---|

- The frontmatter of each Task's `README.md` is the only source of status and priority. A script generates the table. The user changes them by asking the Copilot.
- Priority: `high`, `medium`, `low`.
- Status:

| Status | Meaning |
|---|---|
| `todo` | not started |
| `in progress` | being worked on |
| `stalled` | cannot or did not continue, including waiting for review. Commentary says why. |
| `done` | approved by the user; the last step before archiving |

- A cancelled Task is also archived, labelled as cancelled.
- If the user cannot continue a Task, it becomes `stalled`.

### 5.3 Timestamps and inactivity

- The Task's `README.md` frontmatter holds the time of the last activity.
- The agent updates it each time it finishes an answer that worked on the Task, as a commit records its own time.
- More than one working day without activity makes an `in progress` Task `stalled`, with the comment "stopped suddenly".
- Nothing runs in the background. This is checked when a Session starts or the task list is used.

### 5.4 Priority warning

When the user starts or resumes a Task while a higher-priority one is `todo` or `in progress`, the Copilot warns them once. Time spent is not measured.

## 6. Solving a Task

### 6.1 Task folder

```text
tasks/<task>/
├─ README.md           metadata, overview, current state, next step
├─ source/             downloaded Tracker material and the user's input
├─ plan/<project>.md   work needed in each Project
└─ adr/                decisions that belong to this Task
```

- Everything needed to continue is in the folder: decisions, what has been done, branches or worktrees, blockers and the next step.
- A new Session, also under another harness, continues from the folder alone. It never depends on the earlier Session.
- Chat transcripts and records of the user's answers about a Task are not saved. The decisions that result are. The Tracker item's discussion is saved in `source/`.

### 6.2 Workflow for a Tracker item

1. The user gives the number of a Tracker item whose description an analyst wrote.
2. All its information is downloaded: description, files, discussion and Project details.
3. From those files the agent writes the Task's `README.md`: a high-level description of the feature, with a Mermaid diagram.
4. For each Project involved, it writes `plan/<project>.md`, saying what must be done there to deliver the whole feature.
5. The user adds their own thoughts.
6. The user has the result grilled. `task-solver` offers this step. The user may run `grill-with-docs` for it, and the skill does not depend on that.
7. The user approves.
8. Implementation.

Changes made in the Tracker after the download are tracked.

A Task without a Tracker item uses only the parts it needs. The diagram and grilling are optional.

- A Project's glossary and ADRs are kept in the LLM wiki, written through `llm-wiki`. The Copilot writes none of its documentation into the Project.
- ADRs that cover several Projects, or only the Task, go in `tasks/<task>/adr/`.

### 6.3 Worktrees

For a Task that changes code in a git Project, the Copilot asks whether to use a new worktree next to the Project or the current checkout, and recommends the worktree. The choice is recorded in the Task, so later Sessions do not ask again.

### 6.4 Images

The model reads images directly. If it cannot, it says so instead of guessing. A separate OCR tool is deferred.

### 6.5 Completion

1. The user approves the result.
2. The Task folder moves to `llm-wiki/raw/`.
3. The material is processed and `llm-wiki/wiki/` is updated.

- Archived Tasks are not shown in the task table.
- When more work is asked for on an archived Task, the Copilot asks whether to take it out of the archive.
  - If the user agrees, the folder moves from `raw/` back to `tasks/` and the Task becomes `in progress`. After approval it is archived again and the wiki is updated.
  - Otherwise a new Task is created, with a link to the archived one.

## 7. LLM wiki

- Based on [Andrej Karpathy's LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f). The gist describes an idea for an agent to adapt, not a finished prompt, and shows no license.
- init-copilot ships its own short, tested wording of the rules and credits the gist.
- All wiki rules live in the `llm-wiki` skill. There is no `llm-wiki/AGENTS.md`.
- The wiki also holds information about Projects.

## 8. Projects

- Existing Projects are asked about at installation. More can be added later.
- `project-onboarding` asks the onboarding questions and passes the results to `llm-wiki`, which alone writes them. The user's answers are stored in `raw/`, because they describe what to keep about the Project. The Project page goes in `wiki/projects/`.
- A Project page holds the Project's path, how to run and test it, the user's rules, and links to useful scripts and documents.
- It points to material in the Project instead of copying it.
- Only scripts written by the Copilot go in `tools/`.

## 9. Tracker

- Optional. Installation asks whether there is one and how to reach it.
- If there is one, the agent builds tools in `tools/tracker/` that fetch only the information needed. Access is **read-only**.
- Any Tracker is supported this way. OpenProject is the main one tested.
- What is specific to this Tracker is recorded: its data, formats and terms. The Tracker's own terms go in the Copilot's glossary.
- Changes are detected by fetching again and showing what is new, when a Task is resumed or the user asks.

## 10. Skills

Each kind of data has exactly one owner skill. Other skills go through the owner.

| Skill | Owns |
|---|---|
| `task-manager` | task table, statuses, priorities, naming, creating and archiving Tasks. Checks current Tasks. |
| `tracker-connector` | Tracker connection, information about it, fetching, change detection |
| `task-solver` | work inside one Task folder: plan, progress, handoff |
| `project-onboarding` | the onboarding of Projects. It stores nothing itself. |
| `llm-wiki` | `llm-wiki/` and its rules |
| `copilot-updater` | supplied files |

Example: "do the task #123" runs `tracker-connector` (fetch), then `task-manager` (create), then `task-solver` (solve).

### 10.1 Task naming

- The naming scheme is chosen at installation and stored in `config/`.
- Recommended scheme:
  - Tasks with a Tracker item: the Tracker's name or abbreviation, such as `OP-` for OpenProject.
  - Other Tasks: `folder-name-topic`, with dashes instead of spaces, such as `riso-docs-update-README.md`.

## 11. Updates

- There must be a way to bring an existing Copilot up to date after any change in init-copilot.
- Every file is either **supplied** or the **user's**:
  - Supplied files come from init-copilot, and an update may change them.
  - The user's files are Tasks, the wiki, the glossary, Tracker tools and everything chosen at installation. Skill folders hold supplied files only.
- A version number and ordered migration notes handle structural changes.
- If the user edited a supplied file, the updater shows the difference and asks.
- `copilot-updater` asks for the source link before **every** update and **never saves it**.

## 12. Requirements for init-copilot itself

- Skills are orthogonal. Nothing is duplicated, and every skill and agent has a distinct job.
- Naming and structure are consistent throughout.
- Installation is simple (section 3).
- Updates are supported (section 11).
- Skills are written with `writing-skills`.
- Testing is kept in proportion:
  - automated tests for the scripts, on Windows, and on Linux where an environment is available;
  - short subagent scenarios only for rules an agent is likely to skip, such as updating the timestamp or archiving only after approval;
  - one full run: installation into a temporary folder, then one Task from creation to archive, including a check that Claude Code loads skills through the link.
- Supplied files are in English. Replies, Task documents and wiki pages use the language chosen at installation. Downloaded Tracker material keeps its original language.
