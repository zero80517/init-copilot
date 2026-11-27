# Prerequisites

For the agent running an installation or an update. **Do not continue until every check passes.** There is no fallback: never imitate a missing skill from memory.

## Requirements

| Need | Check |
|---|---|
| Claude Code or OpenCode | the harness you are running in. No other harness is supported: stop. |
| Windows or Linux | |
| git, with `user.name` and `user.email` set | `git --version`, `git var GIT_AUTHOR_IDENT` |
| Python 3.8 or later | `python --version`, then `python3 --version`. Use whichever prints Python 3 in every later command. |
| Skills `writing-skills`, `grill-me`, `grill-with-docs`, `grilling`, `domain-modeling` | see below |

`grill-with-docs` only loads `grilling` and `domain-modeling`, and in Claude Code only the user can run it. That is why those two are loaded directly.

Check only the harness you are running in. **Skip what is already installed**, because a second copy shows every skill twice. Tell the user what each command changes in their global setup, and ask before running it. If you cannot run a command, give it to the user.

## Claude Code

```
claude plugin install superpowers@claude-plugins-official
claude plugin install mattpocock-skills@claude-plugins-official
```

`superpowers` provides `writing-skills`. `mattpocock-skills` provides the other four. Inside a session, the same commands are `/plugin install <name>@claude-plugins-official`.

## OpenCode

No step needs Node.js.

**`writing-skills`** comes with the superpowers plugin. In the OpenCode config file, add this entry to the `plugins` list (OpenCode 2.0.4 or later) or the `plugin` list (version 1), keeping the entries already there:

```
superpowers@git+https://github.com/obra/superpowers.git
```

**If the plugin fails to load**, download the skills instead. `git clone --depth 1 https://github.com/obra/superpowers.git` into a new temporary folder, then copy these whole folders into `~/.config/opencode/skills/`:

- `skills/writing-skills`
- `skills/test-driven-development` (`writing-skills` requires it)

Do not use the npm fallback in the superpowers instructions.

**The other four:** `git clone --depth 1 https://github.com/mattpocock/skills.git` into a new temporary folder, then copy these whole folders into `~/.config/opencode/skills/<name>/`:

- `skills/engineering/grill-with-docs`
- `skills/engineering/domain-modeling`
- `skills/productivity/grilling`
- `skills/productivity/grill-me`

Copy whole folders: `domain-modeling` needs the format files beside its `SKILL.md`. If a path no longer exists, find the folder that holds the skill of that name; do not guess. Delete the temporary clones. Downloaded skills do not update themselves; copy them again to update.

`~` is the user's home folder, `%USERPROFILE%` on Windows.

## Final check

- `writing-skills`, `grilling` and `domain-modeling` appear in your skill list, and each loads.
- `grill-with-docs` is installed. In OpenCode it appears with the others. Claude Code hides it from you: confirm that its `SKILL.md` exists in the installed `mattpocock-skills` plugin or in a skills folder, or ask the user whether `/grill-with-docs` autocompletes.

New skills usually appear only in a new session. If one is missing after installing, ask the user to restart the harness and start the installation or update again. **Stop here until all checks pass.**
