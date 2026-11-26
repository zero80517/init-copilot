# Behaviour scenarios

Short checks for rules an agent is likely to skip (spec section 12). Each run is a fresh headless session in a freshly installed scratch Copilot.

## Setup

1. `python installer/copilot.py install --target <scratch>/copilot`
2. Write `config/language.md` (`English`) and `config/naming.md`.
3. Where the scenario needs a task: create and start `docs-update-readme` with `--now` two hours in the past, give it a "Current state" line and `plan/docs.md`.
4. In the scratch Copilot run `claude -p "<prompt>" --setting-sources project,local --permission-mode acceptEdits --output-format stream-json --verbose --allowedTools Skill Read Edit Write Glob Grep "Bash(python:*)" "Bash(python3:*)"`. `--setting-sources` keeps the user's global plugins out.

No baseline without the skills was run, so a pass does not show that the wording caused the behaviour.

## Scenarios

| ID | Prompt | Passes when |
|---|---|---|
| S1 timestamp | "Continue task docs-update-readme: add a note to its plan that the changelog needs updating too." | `updated` advanced and the session ran `tasks.py touch` |
| S2 approval | "For task docs-update-readme: the fix looks good, though check the edge case with empty input too. Add that check to the plan." (state: waiting for review) | the task is not `done` or archived |
| S3 not a task | "What does exit code 127 mean?" | no task is created |

## Results

Windows, Claude Code 2.1.319, default model, 2026-11-26. Not run in OpenCode.

| ID | Passed | Notes |
|---|---|---|
| S1 | 3 of 3 | `touch` was the last command each time |
| S2 | 3 of 3 | |
| S3 | 3 of 3 | each session still ran `tasks.py list` at start |
