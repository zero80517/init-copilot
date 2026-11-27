# External writes are limited and approved one at a time

Writes to the Tracker and Forge are Capabilities that the user grants, and the generated tools contain code only for the granted ones. Only two kinds can be granted: adding comments and review replies, and changing existing items, including closing and reopening them. A grant is not enough by itself: before each write, the Copilot shows the exact target and content and waits for the user's approval.

No Capability covers deleting anything, editing an existing comment, creating items such as repositories, Tracker items or pull requests, merging, or giving a review verdict. The Copilot also never runs `git push`, even when asked. Repository work goes through git and stays local, and the API is used only for what git cannot do.

These actions are visible to other people, and many are hard or impossible to undo. We rejected full read and write access, writing on the strength of a grant alone, and letting the Copilot push or open pull requests with approval. The cost is that the user does these things themselves.
