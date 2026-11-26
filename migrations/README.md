# Migration notes

An update replaces only supplied files, those in `template/`. Add a migration note whenever a change also needs the user's files altered: a renamed folder, a new setting in `config/`, a new frontmatter key in existing tasks, a changed Tracker tool contract.

- Name the note after the version that introduces the change: `0.2.0.md`.
- Raise `VERSION` to that number in the same commit.
- Write it as instructions for the agent running the update.
- Make each step safe to run twice. An update that stops halfway is run again from the start.
- Say which user files a step changes, and what to ask the user first.

A new file in `seed/` reaches existing Copilots only through a migration note.
