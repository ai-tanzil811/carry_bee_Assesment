# VS Code Agent Prompt — Start the Assessment

Read `AGENTS.md`, `.github/copilot-instructions.md`, and all files in `agents/`.

Act as the orchestrator. Do not begin by writing large amounts of code.

1. Inspect the repository and all supplied assessment instructions/data.
2. Produce `docs/agent-discovery.md`, `docs/requirements-traceability.md`, and `docs/assumptions.md`.
3. Identify the existing Supabase connection/configuration without printing secrets.
4. Identify which tables already exist and whether source data has been loaded.
5. Report exact commands needed to validate connectivity and data.
6. Propose a staged implementation plan with file ownership per specialist.
7. Stop and ask for approval before migrations, data replacement, or destructive operations.

Do not invent data or assume the existing schema matches a proposed schema.
