# Forge tool contract

`tools/forge/forge.py` meets the whole of `.agents/skills/tracker-connector/references/tool-contract.md`, with the differences below. Read that first.

## Commands

```
python tools/forge/forge.py fetch REPO NUMBER --out DIR
python tools/forge/forge.py CAPABILITY REPO NUMBER [options] [--body-file FILE] [--dry-run]
```

## Output

| Path | Content |
|---|---|
| `item.md` | the pull request: title, state, source and target branches, head commit, other fields and the full description |
| `discussion.md` | comments, reviews with their verdicts, and review comments with file and line, oldest first, each with author and time, then the activity |
| `checks.md` | CI results for the head commit |
| `repository.md` | basic details of the repository: description, default branch, address |
| `attachments/` | images and files used in the description or comments |

Write every file even when there is nothing to put in it, and say so inside. Do not fetch diffs or file contents: git provides them. In `checks.md`, leave out values that change while a check is still running, such as elapsed time.

Read the address and credentials from `config/forge.json`.
