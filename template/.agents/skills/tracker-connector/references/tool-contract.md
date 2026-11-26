# Tracker tool contract

`tools/tracker/tracker.py` is written for one Tracker. Every such tool meets this contract, so the rest of the Copilot does not depend on which Tracker it is.

## Command

```
python tools/tracker/tracker.py fetch ITEM_ID --out DIR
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

## Rules

- **Read only.** Send only requests that read. Include no code that creates, changes, comments or deletes. If the Tracker's API reads through POST, as some query APIs do, use it only for queries and say so in a comment.
- **Stable.** While the item is unchanged, a new fetch produces identical files. Add no fetch time, use a stable order, and leave out values that change on every request, such as signed download links.
- **Original language.** Keep text as the Tracker returns it. Do not translate or summarize.
- **Only what a Task needs.** Fetch this item, its discussion, its files and its project's details. Do not crawl linked items; list them in `item.md`.
- **Complete or failed.** Follow every page of paged results. On any failure, print the reason to stderr and exit `1`. Write `item.md` last, so that a folder without it is recognizably incomplete.
- **Safe file names.** Names of attachments come from the Tracker. Keep only the final path component, replace characters that Windows or Linux forbid, and give duplicates distinct, stable names. Never write outside `DIR`.
- **Connection.** Read the address and credentials from `config/tracker.json`, found relative to the Copilot folder. Never print credentials, including in error messages.
- **UTF-8.** Write every text file as UTF-8 with LF line endings.
