# Update a Copilot

For the agent updating a Copilot. `<source>` is the temporary clone that holds this file, and `<copilot>` is the Copilot folder. Follow the steps in order.

Never write the source's address anywhere in the Copilot.

## 1. Prerequisites

Follow `<source>/PREREQUISITES.md`. Stop until it passes. Use `grilling` for the choices you put to the user, and `writing-skills` for any change you make to files that were generated for this installation.

## 2. Uncommitted changes

If `<copilot>/.copilot/manifest.json` contains `updating_to`, an earlier update stopped partway. Commit nothing; continue with step 3.

Otherwise, if `git -C <copilot> status --porcelain` shows changes, show them and ask the user to let you commit them. Without a commit, stop.

## 3. Plan

```
python <source>/installer/copilot.py update-plan --target <copilot>
```

This changes nothing. It prints the versions, the files to `add`, `replace` and `delete`, the user's edits that are `kept`, the `conflicts` with a diff for each, and the `migrations`.

## 4. Decide

Summarize the plan. For every conflict, show its diff and ask: **take** the new version, or **keep** theirs? In the diff, `-` lines are the user's and `+` lines are new. Recommend one and say what the other would lose. A kept file is asked about again only when the source changes it again.

Do not merge a conflicted file on your own. If the user wants both changes, take the new version, then re-apply their change and show it to them.

## 5. Apply

```
python <source>/installer/copilot.py update-apply --target <copilot> --take PATH --keep PATH
```

Give one `--take` or `--keep` for each conflict, and none if there are no conflicts.

## 6. Migrations

Carry out each listed file from `<source>/migrations/`, in the order listed. They change the user's own files: say what each one will change, and ask where it says to ask. If one fails, stop and report it. Do not run step 7. Running the update again is safe.

## 7. Finish

```
python <source>/installer/copilot.py update-finish --target <copilot>
```

This records the new version, repairs the skills link and commits everything, including the migrations' changes. Report what changed and what was kept, then tell the user to start a new session.

To undo a finished update, ask first, then revert its commit with git.
