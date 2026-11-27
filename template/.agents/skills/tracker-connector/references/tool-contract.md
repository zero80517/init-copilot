# Tracker tool contract

`tools/tracker/tracker.py` is written for one Tracker. Every such tool meets this contract, so the rest of the Copilot does not depend on which Tracker it is. The Forge tool meets it too, with the differences in `forge-connector`'s contract.

## Commands

```
python tools/tracker/tracker.py fetch ITEM_ID --out DIR
python tools/tracker/tracker.py CAPABILITY ITEM_ID [options] [--body-file FILE] [--dry-run]
```

Python standard library only, in one file. `DIR` is a new or empty folder.

## Output

| Path | Content |
|---|---|
| `item.md` | title, fields and the full description |
| `discussion.md` | comments, oldest first, each with author and time, then the item's activity |
| `project.md` | details of the Tracker's project that the item belongs to |
| `attachments/` | the item's files, including images used in the description or comments |

Write `discussion.md` and `project.md` even when there is nothing to put in them, and say so inside.

## Write subcommands

One for each granted capability, named after it, such as `comment` or `set-status`.

- Text comes from `--body-file`, read as UTF-8.
- `--dry-run` prints the target, with its title, and the exact content or the old and new values, and sends no writing request.
- Make one writing request and never retry it. On failure, print the reason to stderr and exit `1`.

## Rules

- **Fetch only reads.** If the API reads through POST, as some query APIs do, use it only for queries and say so in a comment.
- **Only what was granted.** Include no writing code for anything that is not a granted capability.
- **Stable.** While the item is unchanged, a new fetch produces identical files. Add no fetch time, use a stable order, and leave out values that change on every request, such as signed download links.
- **Original language.** Keep text as the Tracker returns it. Do not translate or summarize.
- **Only what a Task needs.** Fetch this item, its discussion, its files and its project's details. Do not crawl linked items; list them in `item.md`.
- **Complete or failed fetch.** Follow every page of paged results. On any failure, print the reason to stderr and exit `1`. Write `item.md` last, so that a folder without it is recognizably incomplete.
- **Safe file names.** Names of attachments come from the Tracker. Keep only the final path component, replace characters that Windows or Linux forbid, and give duplicates distinct, stable names. Never write outside `DIR`.
- **Connection.** Read the address and credentials from `config/tracker.json`, found relative to the Copilot folder. Never print credentials, including in error messages.
- **UTF-8.** Write every text file as UTF-8 with LF line endings.
