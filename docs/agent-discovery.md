# Repository and Data Discovery

## Repository inventory

- `AGENTS.md` — repository workflow, data, safety, and deliverable instructions.
- `README.md` — current repository map and implementation status.
- `.github/copilot-instructions.md` — assessment-specific assistant instructions.
- `.github/skills/courier-assessment/SKILL.md` — assessment workflow skill.
- `.mcp.json` — MCP server configuration; server name observed: `supabase`. Configuration values are intentionally not reproduced here.
- `VSCODE_RUNBOOK.md` — setup and staged assessment workflow guidance.
- `agents/00-orchestrator.md` through `agents/06-report-presentation.md` — role-specific workflow guidance.
- `prompts/00-run-orchestrator.md` through `prompts/05-final-review.md` — staged assessment prompts.
- `deliverables/Data Analyst Technical Assessment.md` — assessment brief and business rules.
- `data/raw/` — six supplied CSV datasets.
- `supabase/config.toml` and `supabase/migrations/` — Supabase CLI configuration and the versioned schema/view migrations.
- `src/index.html` — static dashboard frontend; `api/dashboard.js` — Vercel serverless API proxy.
- `data/processed/`, `data/exports/`, `sql/validation/`, `deliverables/reports/`, `deliverables/dashboard/`, `deliverables/presentation/`, `deliverables/sql_results/`, and `tests/` — assessment work areas and deliverables.
- `scripts/` — now contains the source contract, read-only inspection/validation tools, and guarded loader; it originally contained only a placeholder.
- `sql/` — contains the review-only raw schema proposal; the original folder contained only a placeholder.
- `skills-lock.json` — skills lock/configuration file.

No workbook or XLSX file was present. No root `agent.md` or `README.md` existed before this restructure; `AGENTS.md` was present.

## Supabase inspection

The configured Supabase MCP connection responds to queries, and the project URL matches the user-provided endpoint. On 2026-12-18, after explicit approval:

- Migration `20261217203342` created the private `assessment_raw` schema and six empty raw tables with RLS enabled. Neither `anon` nor `authenticated` can select from those tables.
- Migration `20261217204902` created six views in `public` for status and hub/day/week aggregate metrics. Only `anon` has SELECT on those views; raw IDs and COD fields are not projected.

All six source tables remain empty. A direct PostgreSQL connection URI is not configured in the agent environment, so local CSV ingestion is pending. Supabase-managed `auth`, `realtime`, `storage`, and `vault` schemas were not modified. No credential values are recorded here.

## CSV inventory and data profile

All six CSVs are UTF-8/UTF-8-BOM-readable, have headers, and contain no fully duplicated rows. Row counts exclude the header. Null counts below count empty fields. Date ranges reflect parseable date/time values as stored in each file.

| File | Rows | Columns | Nulls | Date range | Duplicate key groups |
|---|---:|---|---|---|---|
| `agents.csv` | 64 | `agent_id`, `agent_name`, `hub_id`, `salary_type`, `joining_date`, `active_status` | None | `joining_date`: 2024-01-05 to 2026-10-06 | `agent_id`: 0 |
| `costs.csv` | 5 | `what`, `amount_bdt`, `when_charged` | None | No date column | `what`: 0 |
| `hubs.csv` | 6 | `hub_id`, `hub_name`, `cluster` | None | No date column | `hub_id`: 0 |
| `order_logs.csv` | 51,190 | `log_id`, `order_id`, `agent_id`, `status`, `hold_reason`, `event_time`, `attempt_no` | `hold_reason`: 48,148; all other columns: 0 | `event_time`: 2026-10-13 08:00:00 to 2026-10-26 20:18:00 | `log_id`: 0 |
| `orders.csv` | 22,789 | `order_id`, `hub_id`, `created_at`, `final_status`, `cod_amount`, `delivery_charge` | None | `created_at`: 2026-10-13 06:00:00 to 2026-10-26 09:29:00 | `order_id`: 0 |
| `volume_forecast.csv` | 24 | `hub_id`, `week_start`, `week_end`, `expected_orders` | None | `week_start`: 2026-10-27 to 2026-11-17; `week_end`: 2026-11-02 to 2026-11-23 | (`hub_id`, `week_start`, `week_end`): 0 |

`costs.csv` does not duplicate its `what` values. Key-candidate checks above are descriptive checks, not a declaration of enforced database constraints.

## Gaps and assumptions to resolve

- The brief describes three cost-sheet tabs (`agent_salary`, `costs`, and `rules`), but only `costs.csv` is present. The salary and policy tables/rates are unavailable locally.
- No XLSX workbook is present to inspect for sheet names or additional values.
- The brief defines date boundaries, attempt-event semantics, capacity, and operating days; see it before applying those business rules in analysis.
- Empty work areas do not imply that assessment deliverables or source files have been created.
- A repeatable PowerShell CSV header/row/null check is recorded in `docs/requirements-traceability.md`.
- The implemented Python validation suite reports no schema, key, foreign-key, domain, type, or forecast-window issues for the supplied CSVs.
- A direct PostgreSQL connection URI is not configured in the agent environment, so the local file-based loader cannot yet transfer CSVs. The Supabase MCP connection itself remains available for SQL and metadata operations.
- The Vercel dashboard integration is implemented locally but still needs Vercel environment configuration and deployment; no deployment has been run.
