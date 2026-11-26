# Sessions start in the Copilot folder

Every Copilot session starts in the Copilot folder and reaches Projects by their paths. This gives one entry point and installs nothing globally or inside the user's Projects, so the skills can stay local to the Copilot. We rejected global installation, and per-Project installation, so that sessions could start anywhere. The cost is that a Project's own agent instructions and skills may not load automatically, so the Copilot must read them before working on that Project.
