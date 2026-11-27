---
name: project-onboarding
description: Use when the user wants the Copilot to handle a new project, or to change what it knows about how to work with one
---

# Project onboarding

Learn what the Copilot needs to work on a project. This skill writes no files: `llm-wiki` stores what you learn.

## Before asking

1. Get the path. If it does not exist, say so and ask again. A project need not be a git repository.
2. Use `llm-wiki` to check whether this project is already registered, by path as well as by name. If it is, update that page; do not add a second one.
3. Read the project without changing anything in it: its readme, its agent instructions (`AGENTS.md`, `CLAUDE.md`), manifests, scripts and docs.

## The interview

Ask **only what you could not find out** from the project. Ask one question at a time, each with your suggested answer, so the user can just confirm it.

| Topic | What to learn |
|---|---|
| Identity | name, path, and repository on the forge (from the git remote) |
| Purpose | what the project is for |
| Working with it | how work on it should be done: branches, reviews, where changes go |
| Running and testing | the commands, and what they need |
| Rules | what the user always or never wants done here |
| Useful material | scripts, instructions and documents worth knowing about |
| Anything else | what else is worth keeping |

If the user does not know or wants to skip a topic, leave it out. Do not fill it with a guess.

## Handing over

Use `llm-wiki` to store:

- the user's answers in `raw/projects/<project>/onboarding.md`, because they say what to keep about the project;
- the project page, built from those answers and from what you read, in `wiki/projects/<project>/`.

For useful scripts and documents, record where they are and what they are for. Do not copy them.

Finish by showing the user the project page.
