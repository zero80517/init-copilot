---
name: copilot-updater
description: Use when the user asks to update the Copilot, or when its skills are missing or not loading after the folder was moved
---

# Copilot updater

Bring this Copilot up to date with init-copilot. This skill only fetches the new version. **The steps, and what they require, come from that version.**

## Update

1. **Ask the user for the source link, every time**, even if it appeared earlier in this session or you think you know it. Repeat it back and get a confirmation.
2. Clone it into a new temporary folder outside the Copilot.
3. Read `UPDATE.md` in the clone and follow it. If there is none, this is not an init-copilot source: stop and tell the user.
4. Delete the temporary folder, also when the update stops partway.

**Never save the link** in the Copilot: not in a file, a task, the wiki, a commit message or a git remote.

## Repair the skills link

After the Copilot folder is moved or copied, Claude Code may stop finding the skills. From the Copilot folder:

```
python .agents/skills/copilot-updater/scripts/link.py create --root .
```

Then the user starts a new session.
