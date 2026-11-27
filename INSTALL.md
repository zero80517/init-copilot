# Install a Copilot

For the agent installing a Copilot. Follow the steps in order.

A **Copilot** is a folder from which an agent helps its user work with the projects on their computer. Every later session starts in it.

## 1. Get this repository

Clone the repository this file came from into a new temporary folder. For the quick-install link that is `https://github.com/zero80517/init-copilot.git`. Below, `<source>` is that clone. If you are already reading this file from a local copy of the repository, that copy is `<source>`.

## 2. Prerequisites

Follow `<source>/PREREQUISITES.md`. Stop until it passes.

## 3. Load the interview skills

Load `grilling` and `domain-modeling` and use them for every question below: ask in rounds, give your recommended answer with each question, and look up facts yourself instead of asking.

Where `domain-modeling` would write a glossary or an ADR, write into the **Copilot**, never into `<source>` or into a user's project:

- terms of the Copilot and its tracker go in the Copilot's `GLOSSARY.md`;
- anything about one project goes in the Copilot's LLM wiki, as its `llm-wiki` skill describes.

## 4. Create the Copilot

Ask where to put the Copilot folder. It must be new or empty, and outside `<source>`. Then run:

```
python <source>/installer/copilot.py install --target <copilot>
```

It creates the folders, a local git repository and the skills link, and makes the first commit. If it refuses, tell the user why.

Tell the user now: **the Copilot's git history keeps everything**, including tracker tokens and downloaded tracker material, even after the files are deleted. No remote is added.

The new skills are not loaded in this session. In the steps below, **read the named `SKILL.md` under `<copilot>/.agents/skills/` and follow it**, running its commands from `<copilot>`.

## 5. Language

Ask which language the Copilot should use for replies and for task and wiki documents. Write `<copilot>/config/language.md`. Use that language from now on. The supplied files stay in English.

## 6. Existing projects

Ask which existing projects the Copilot should handle. None is a valid answer. Onboard each one with `project-onboarding`, storing results with `llm-wiki`.

## 7. Tracker and Forge

Ask whether there is an external task tracker. If not, skip this part.

If there is, follow "Setup or repair" in `tracker-connector`. Use `writing-skills` for the quality of what you write for this installation, such as `config/tracker.md`. Setup includes choosing the write capabilities (none is preselected), fetching an item the user chooses and having the user check the result. **If that check fails, fix the tool or tell the user the tracker is not set up; do not report it as working.**

Then ask whether there is a Forge (GitHub, GitLab, Gitea or similar) that holds the repositories of the Projects. If not, skip this part. If there is, follow "Setup or repair" in `forge-connector`, with the same checks on a real pull request.

## 8. Task names

Ask for the naming scheme for task folders. Recommend:

- a task with a tracker item: the tracker's name or abbreviation and the item number, such as `OP-6444` for OpenProject;
- any other task: `folder-name-topic`, with dashes instead of spaces, such as `riso-docs-update-README.md`.

Write the chosen scheme to `<copilot>/config/naming.md`.

## 9. Glossary

Fill `<copilot>/GLOSSARY.md` with the terms that came up, including the tracker's.

## 10. Check and commit

From `<copilot>`:

```
python .agents/skills/copilot-updater/scripts/link.py verify --root .
git add -A
git commit -m "copilot: configure"
```

Delete the temporary clone, if you made one. Do not write its address anywhere in the Copilot.

## 11. Hand over

Tell the user to start a new session **in the Copilot folder** and to confirm that these six skills are listed: `task-manager`, `task-collaborator`, `tracker-connector`, `forge-connector`, `project-onboarding`, `llm-wiki`, `copilot-updater`. The installation is not confirmed until they are. If they are missing in Claude Code, run in the Copilot folder:

```
python .agents/skills/copilot-updater/scripts/link.py create --root .
```
