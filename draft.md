Prerequisities for best generation

- grill-with-docs
- writing-skills
- OpenCode or Claude Code. Another harness doesn't support

This project is to help initialize copilot: handler of all necessary projects in PC.
The copilot helps user to use its PC effectively.

Initialize copilot folder. Ask the user where to put it.

The copilot folder structure

```text
copilot
 ├─tasks
 │  └─...
 ├─tools
 │  └─...
 ├─llm-wiki
 │  ├─raw
 │  ├─wiki
 │  ├─AGENTS.md with the prompt from Andrej Karpathy
 │  └─...
 └─...
```

Ask about existing projects to handle

# Features

## Task Management

When you do any task you manage table `tasks/README.md` with

|Task|Priority|Status|Commentary|
|---|---|---|---|

Statuses: in progress, stalled
Priority: high, medium, low

If stalled write in Commentary what happened

- make timestamps, if more than a day the last action mark it stalled and add comment (stopped suddenly)

If the user spend too much on not top priority tasks notify about it

## Task solver

Workflow is

### Do task

When you do any task place all necessary information to the tasks/<current task> folder, like current status etc.
- Store meta info in README.md
- store the last timestamp in frontmatter
- store session info so the user could start new session and continue the task, like in another harneess or something

> Я кидаю нейросети номер таски из системы где задачки описаны аналитиком, нейросеть скачивает оттуда всю инфу, потом я на основе этих md файлов прошу создать readme.md где описано верхнеуровнево фича (в виде mermaid) а потом по каждому проекту md файлы отдельно что нужно сделать чтоб собрать полноценную фичу. Потом уже на это накидываю свои мысли и grilme сверху

If the user can't continue developing the task, mark the task as stalled

### Task solved

When you successfully solved the task (I mean the user approved it) move the task folder to the llm-wiki/raw.
Process it and update the llm-wiki/wiki

# Meta

## GLOSSARY.md

Filled 

- Ask about external task tracker

## Other

Store all copilot specific skills in .agents/skills, make symlinks for .opencode and .claude

Store all tools in `tools`, like scripts etc. 

# Skills

## task-manager

Do all task management

Has a `reference` folder which is filled during installation. Ask the user:

- Naming scheme for new tasks in tasks folder
- Recommend
  - use the external task tracker name like Open Project or something else, or abbreviation like `OP-` for the related tasks
  - for unrelated tasks use `folder-name-topic` (dashes instead of spaces), like `riso-docs-update-README.md`

Skill should do

- проверяет текущие задачи
- ==брать инфу из OP==! Спроси про внешний треуер и как постучать
  - особенности OP внеш трекера, что там, формат, дейтельность в glossary etc.
  - можно тогда сразу по задаче спрашивать?

## task-tracker

Stores meta about existing external task tracker. Have scripts to fetch data from it

## task-worker

Solves tasks

- ocr? чтобы разбират текст из ь изображения?
- worktree? start new task in its worktree next to the project ? or ask to continue 
  - store any necessary information in the task that new session could continue. ==независимо от сессии==!


## llm-worker

To process all llm-wiki stuff

## project-worker

Adds project

Asks questions about the project

- Like how to process this project?
- Any info that I should store?
  - For example if the project contains useful scripts, the project worker should save that info in the copilot

I think the meta of the skill it to store any valuable info about existing projects, IDK. OR not. Think about that

When the user ask "Do the task #...", it downloads all files, discussion and details about the project. Also it should track changes in the external task manager

## copilot-updater

Update the copilot for any changes
Ask the github link from the user, do not store it here

# Requirements to this project (the init-copilot project)

- All skills must be orthogonal. Do not duplicate anything. All skills, agents should be destinct
- Naming scheme, all the stuff should be alligned
- Have simple installation like 

**Quick install:** tell your agent (Claude Code or OpenCode):

```
Fetch and follow instructions from https://raw.githubusercontent.com/zero80517/init-copilot/refs/heads/main/INSTALL.md
```

- HAVE THE UPDATE MECHANICS
  - If anything changes in this project, there should be update mechanics for existing one
