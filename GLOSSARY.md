# init-copilot

init-copilot sets up a personal copilot: one workspace from which an agent helps its user work with the projects on their computer.

## Language

**Copilot**:
The user's workspace that holds their **Tasks**, tools and **LLM wiki**. Every copilot **Session** starts in it. It is unrelated to GitHub Copilot or Microsoft Copilot.
_Avoid_: Hub, assistant

**init-copilot**:
The distribution from which a **Copilot** is installed and updated. It holds no user data.
_Avoid_: Copilot (when this repository is meant)

**Project**:
An existing body of work on the user's computer that the **Copilot** knows about and helps with.
_Avoid_: Repo (a project need not be one)

**Task**:
One piece of work the user asks for, such as "solve #6444" or "generate new cards". The **Copilot** does not split it into further tasks, and a passing question is not one. It may involve several **Projects** and at most one **Tracker item**.
_Avoid_: Ticket, issue, subtask

**Stalled**:
The status of a **Task** that cannot or did not continue, always with a stated reason.
_Avoid_: Blocked, paused, on hold

**Tracker**:
The external system, such as OpenProject, where work is described outside the **Copilot**. It is optional.
_Avoid_: Task manager (that name means the Copilot's own task handling)

**Tracker item**:
One entry in the **Tracker**.
_Avoid_: Task, ticket, work package

**Forge**:
The external system, such as GitHub, GitLab or Gitea, that hosts **Projects**' repositories along with their pull requests, reviews and CI. It is optional. Local git is not part of it.
_Avoid_: Version tracker, code host, remote

**Capability**:
One kind of action on the **Tracker** or **Forge** that the user has chosen to allow the **Copilot**.
_Avoid_: Permission, scope, right

**Session**:
One conversation with an agent. A **Task** outlives its sessions and can continue in a new one, under a different harness.

**Harness**:
The agent program that runs a **Session**: Claude Code or OpenCode.

**LLM wiki**:
The **Copilot**'s long-term knowledge: unchanged source material, and the pages the agent maintains from it. It holds what is known about **Projects**, including their glossaries and decisions, and what was learned from solved **Tasks**.
_Avoid_: Knowledge base, docs
