# init-copilot

Sets up a **Copilot**: a folder from which an AI agent helps you work with the projects on your computer. It tracks your tasks, keeps what it learns about your projects in a wiki, and can read your external task tracker.

It is unrelated to GitHub Copilot and Microsoft Copilot.

## Quick install

**Quick install:** tell your agent (Claude Code or OpenCode):

```
Fetch and follow instructions from https://raw.githubusercontent.com/zero80517/init-copilot/refs/heads/main/INSTALL.md
```

You need Claude Code or OpenCode on Windows or Linux, plus git, Python 3 and a few required skills. Installation stops until they are installed: see [PREREQUISITES.md](PREREQUISITES.md). Node.js is not needed.

Linux is untested.

## Using it

Start every session in your Copilot folder, then ask for work: "solve #6444", "generate new cards".

| Skill | Does |
|---|---|
| `task-manager` | tasks, priorities, statuses, archive |
| `task-collaborator` | works on a task with you: agrees the approach before any change, then solves it so that any new session can continue |
| `tracker-connector` | reads your tracker; writes only what you allow, after you approve each write |
| `forge-connector` | reads your forge (pull requests, reviews, CI); writes only what you allow, after you approve each write |
| `project-onboarding` | learns how to work with a project |
| `llm-wiki` | long-term knowledge, based on Andrej Karpathy's [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) idea |
| `copilot-updater` | updates the Copilot |

## Updating

Ask your Copilot to update. It asks for the source link every time and never saves it. Files that came from init-copilot are updated; your tasks, wiki, glossary, tools and settings are not replaced, though a migration may change them and says so. If you edited a supplied file that also changed, you see the difference and choose.

## Your data and git

The Copilot folder is a local git repository that **tracks everything**: tracker tokens, downloaded tracker material, tasks and the wiki. They stay in its history even after you delete the files. No remote is added and nothing is pushed. Think before you publish or copy the folder, and use a read-only tracker token.

## Developing

- Design: [specification](docs/spec.md), [glossary](GLOSSARY.md), [decisions](docs/adr/), [deferred work](TODO.md).
- `template/` holds the supplied files, `seed/` the starting versions of the user's files.
- Tests: `python -m unittest discover -s tests`. Behaviour checks: [tests/scenarios.md](tests/scenarios.md).
- Changing something that user files depend on needs a [migration note](migrations/README.md).
