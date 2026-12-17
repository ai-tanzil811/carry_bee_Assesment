# Run the CarryBee Agent Pack in VS Code

## 1. Put the files in your repository
Download and extract `carry_bee_agent_pack.zip`. Copy its contents into the root of:
`carry_bee_Assesment/`

Merge folders if they already exist. Do not overwrite an existing `AGENTS.md` or Copilot instruction file without reviewing it first.

Expected layout:
```text
carry_bee_Assesment/
├── AGENTS.md
├── VSCODE_RUNBOOK.md
├── .github/
│   └── copilot-instructions.md
├── agents/
│   ├── 00-orchestrator.md
│   ├── 01-data-engineer.md
│   ├── 02-sql-analyst.md
│   ├── 03-business-analyst.md
│   ├── 04-dashboard-engineer.md
│   ├── 05-qa-reviewer.md
│   └── 06-report-presentation.md
└── prompts/
    ├── 00-run-orchestrator.md
    ├── 01-build-data-layer.md
    ├── 02-sql-questions.md
    ├── 03-strategy.md
    ├── 04-dashboard.md
    └── 05-final-review.md
```

## 2. Open the repository
In VS Code terminal (PowerShell):
```powershell
git clone https://github.com/ai-tanzil811/carry_bee_Assesment.git
cd carry_bee_Assesment
code .
```
If already cloned:
```powershell
cd path\to\carry_bee_Assesment
git status
code .
```

## 3. Configure your AI coding agent
### GitHub Copilot
1. Install/enable GitHub Copilot and GitHub Copilot Chat.
2. Open the repository root in VS Code.
3. Switch Copilot Chat to **Agent** mode.
4. Confirm repository instructions are available. Copilot should read `.github/copilot-instructions.md`; ask it explicitly to read `AGENTS.md` and the relevant specialist file.
5. Paste the prompt from `prompts/00-run-orchestrator.md` into Agent Chat.

### Other VS Code agents
Open the agent/chat panel for your installed coding assistant. Ask it to read `AGENTS.md`, `.github/copilot-instructions.md`, and the relevant `agents/*.md` file before acting. Then paste the matching prompt.

## 4. Start with discovery, not code generation
Run:
```powershell
git status
Get-ChildItem -Force
Get-ChildItem -Recurse -File | Select-Object -ExpandProperty FullName
```
Ask the orchestrator to inspect the assessment instructions, data files, workbook tabs, existing SQL, and Supabase setup. Review its discovery report before approving implementation.

## 5. Supabase connection checks
Use the method already configured in your repository. Do not paste secrets into chat.

If using Supabase CLI and the project is already linked:
```powershell
supabase status
supabase projects list
```
`supabase status` describes local Supabase services; it does not prove that the remote database is reachable.

If you need to link the existing remote project, use the project reference already present in the repository's `.mcp.json` or Supabase configuration:
```powershell
supabase login
supabase link --project-ref YOUR_EXISTING_PROJECT_REF
```
Do not replace the project reference with a new project. Never commit `.env`.

If using a Python PostgreSQL connection, keep the URL in an ignored `.env` file and test connectivity with a small script that prints only success/failure and server version—not the connection string. Never use a service-role key in frontend code.

## 6. Run agents in this order
Run one stage at a time and review outputs before moving on:

1. `prompts/00-run-orchestrator.md` — inventory and plan.
2. `prompts/01-build-data-layer.md` — schema, ingestion, validation.
3. `prompts/02-sql-questions.md` — Q1–Q7.
4. `prompts/03-strategy.md` — Q8–Q10.
5. `prompts/04-dashboard.md` — dashboard.
6. `prompts/05-final-review.md` — QA, report, slides.

Do not ask multiple agents to modify the same files concurrently. Keep one agent responsible for each deliverable.

## 7. Review each stage
Before approving the next stage, ask the agent:
- Which files did you inspect and change?
- Which exact commands did you run?
- What tests passed or failed?
- Which figures were independently verified?
- Which assumptions remain?
- Did you modify the database? If yes, what exact migration/query ran?
- Did you expose or commit any secrets? The answer must be no.

## 8. Useful terminal commands
```powershell
git status
git diff --stat
git diff
python --version
python -m pytest -q
```
Run the dashboard using the command documented by the project (for Streamlit this may be `streamlit run dashboard/app.py`).

## 9. Safe Git checkpoints
After reviewing each completed stage:
```powershell
git add AGENTS.md .github agents prompts VSCODE_RUNBOOK.md
git commit -m "Add assessment agent instructions"
```
For later code stages, stage only the intended files. Inspect `git diff` before committing.

## 10. Final instruction to the orchestrator
When all stages are complete, ask:
"Run the full acceptance checklist in AGENTS.md and the independent checks in agents/05-qa-reviewer.md. Reconcile every result against the source data. List anything incomplete. Do not mark the assessment complete unless all acceptance criteria pass."
