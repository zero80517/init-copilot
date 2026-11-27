# Grilling is the user's choice

Whether to be grilled, or to use any other planning skill, is the user's choice. The user may use whichever they want, such as `grill-me` or `grill-with-docs`. While working on a Task, the Copilot does not start grilling, ask about it or suggest it, and it does not load `grilling` or `domain-modeling`, which those two skills wrap, on its own.

This does not remove planning: solving a Task always begins with the Copilot discussing the solution with the user, before it changes anything. `writing-skills` is not a choice either: the Copilot always uses it when it writes a skill.

We rejected making the Copilot load `grilling` and `domain-modeling` for every Task. It could have, because only the wrappers are reserved for the user, but easy Tasks do not need relentless planning, and only the user knows how much they want for a given Task. We also rejected having the Copilot ask or remind. The cost is that a hard Task gets that level of scrutiny only if the user thinks to ask for it.

Whatever a planning skill records still goes where [ADR 0002](0002-project-knowledge-lives-in-the-llm-wiki.md) says, not into the Project.
