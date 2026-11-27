# TODO

Deferred past version 1.

- [ ] A separate OCR tool for reading text from images, for models that cannot read images.
- [ ] Handle an external version tracker (like gitea, github, gitlab). Ask user similar to an external task tracker. Read/write, but without creation/deletion
  - [ ] better yet, ask the user what capabilities it wants
- [ ] Writing to the Tracker, such as comments and status changes. Version 1 is read-only.
  - [ ] read/write and status changes. **Better yet, ask the user what capabilities are wanted**
- [ ] `task-solver` should be forced to use `grill-with-docs` and `writing-skills` skill when necessary. **So the skills in the installation step are necessery to use the copilot and if the user doesn't have them it's no go**
  - [ ] grill-with-docs when solve tasks, write skills
  - [ ] writing-skills when write skills
  - [ ] It's not only solves the task, but it's discuss the solution
  - [ ] I think we should clarify that `task-solver` is a part of workflow that makes the task `done`, but also involves part with discussion with the user how to solve the task. So it tries to solve the task, but with the user, not by its own
  - [ ] Also create a workflow from task creation with `task-manager` to `llm-wiki` update with mermaid diagram
  - [ ] Maybe the skill requires a better naming to emphasize that
  - [ ] Also it would be greate if something new were added during the discussion the agent could ask the user should it be added to the tracker
- [ ] remove draft.md
