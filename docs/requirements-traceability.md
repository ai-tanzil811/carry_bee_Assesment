# Requirements Traceability and Staged Plan

## Assessment-to-deliverable matrix

| Requirement | Source of truth | Planned output | Status / acceptance evidence |
|---|---|---|---|
| Repository, dataset, and Supabase discovery | `AGENTS.md`, assessment brief, supplied CSVs, `.mcp.json` | `docs/agent-discovery.md` | **Inspected.** Six CSV schemas, counts, nulls, date ranges, key candidates, and missing workbook inputs documented. Supabase MCP is connected; private `assessment_raw` schema was created after explicit approval. |
| Definitions and unresolved inputs | Assessment brief and supplied cost data | `docs/assumptions.md`, later `docs/metric_definitions.md` | **Gaps documented.** `agent_salary` and `rules` sources are missing; no calculations depending on those rates should be finalized. |
| Q1 daily agent productivity | Assessment brief, `agents`, `orders`, `order_logs` source datasets | `sql/q1_productivity.sql`, `deliverables/sql_results/` | **Not started.** Accept when daily attempt outcomes and hub summary reconcile to source events and are independently checked. |
| Q2 Week 1/Week 2 utilisation | Assessment brief and source datasets | `sql/q2_utilisation.sql` | **Not started.** Accept when date boundaries, available-agent-day denominator, 40-attempt capacity, and 85% target are explicit and verified. |
| Q3 Week 2 hold reasons | Assessment brief and event logs | `sql/q3_hold_reasons.sql` | **Not started.** Accept when each hub’s total holds, agent-side share, and top two reasons reconcile to Week 2 events. |
| Q4 outcomes after a hold | Assessment brief and event logs | `sql/q4_held_outcomes.sql` | **Not started.** Accept when each previously held order is counted once using its latest chronological event and hub outcomes reconcile. |
| Q5 high-return agents | Assessment brief, agents, orders, and event logs | `sql/q5_high_return_agents.sql` | **Not started.** Accept when tenure at 2026-10-26 and the return-ratio numerator/denominator are stated and verified. |
| Q6 cost per delivered order | Assessment brief and all required cost-sheet tables | `sql/q6_unit_economics.sql` | **Blocked on missing inputs.** Do not publish a complete result until salary/allowance and policy rules are supplied or approved estimates are explicitly documented. |
| Q7 forecast staffing | Assessment brief, event history, forecast, active-agent counts | `sql/q7_staffing_forecast.sql` | **Not started.** Accept when historical attempts-per-order is measured, operating days and planning target are applied, and staffing is rounded up. |
| Q8 hub-by-hub hiring decision | Verified Q1–Q7 outputs and complete cost rates | `deliverables/reports/strategic_memo.md` | **Blocked on analysis and cost inputs.** Reconcile any recommendation to eight requested hires and show one-time and recurring costs. |
| Q9 BDT 70,000 allocation | Verified Q1–Q7 outputs, costs, and rules | `deliverables/reports/strategic_memo.md` | **Blocked on analysis and cost inputs.** Accept only with total spend at or below BDT 70,000 and traceable, non-double-counted benefits. |
| Q10 first-two-week risks | Verified analysis and assessment dates | `deliverables/reports/strategic_memo.md` | **Not started.** Accept when each proposed trigger has a threshold, owner, cadence, and action, with proposed thresholds distinguished from brief-defined rules. |
| Interactive dashboard | Verified metric layer and chosen stack | `deliverables/dashboard/`, `sql/dashboard_views.sql`, `vercel.json` | **Implemented locally, not deployed.** Uses allowlisted anonymous aggregate views, a hub filter, and loading/error/empty states. Data remains empty until imported; reconcile against populated results before relying on figures. |
| Executive presentation (maximum 8 slides) | Verified report and results | `deliverables/presentation/` | **Not started.** Accept when within the brief’s slide limit and all figures match the approved analysis. |
| Final report, evidence, and QA | Assessment brief and all verified outputs | `deliverables/reports/`, `deliverables/sql_results/`, `docs/qa_report.md`, root `README.md` | **Not started.** Accept when every claim is reproducible, assumptions are visible, and tests or documented blockers are provided. |

## Read-only validation commands

### Supabase MCP

The configured Supabase MCP connection has already returned a successful read-only response. Repeat the metadata check with:

1. `supabase-list_tables(schemas=["public"], verbose=true)`
2. `supabase-execute_sql(query="SELECT current_database() AS database_name, current_schema() AS current_schema, current_user AS connected_role;")`
3. `supabase-execute_sql(query="SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' AND table_type = 'BASE TABLE' ORDER BY table_name;")`

Only query row counts after confirming the relevant table names exist. For a table confirmed to exist, use a read-only query such as `SELECT COUNT(*) FROM public.hubs;`, substituting the verified table name. The current public-schema table listing is empty, so assessment table counts are unavailable.

### Local CSV schemas, row counts, and integrity (Python)

Run from the repository root:

```powershell
python -m scripts.inspect_data
python -m scripts.validate_data
python -m unittest discover -s tests -v
```

These commands were run successfully. They report source headers, row counts, blanks, date ranges, duplicate keys, type/domain issues, forecast coverage, and candidate foreign-key integrity.

## Staged implementation plan and ownership

| Stage | Owner | Scope | Gate before proceeding |
|---|---|---|---|
| 0. Discovery and traceability | Orchestrator | Maintain discovery, assumptions, traceability, verified Supabase status, and staged ownership. | Confirm missing salary/rules inputs and source-of-truth definitions. |
| 1. Data layer | Data Engineer (`agents/01-data-engineer.md`) | Reproducible inspection/validation scripts, data dictionary, quality report, applied schema migration, and guarded loader. | **Partially complete.** Migration `20261217203342` applied; all six target tables are empty. Import waits for a secure direct database URI in the local loader environment. |
| 2. Q1–Q7 analysis | SQL Analyst (`agents/02-sql-analyst.md`) | Implement individual SQL files, definitions, exports, and independent metric checks. | Use only confirmed columns and rules; cost-dependent work remains blocked until inputs are available. |
| 3. Q8–Q10 recommendations | Business Analyst (`agents/03-business-analyst.md`) | Build the hub-level hiring case, constrained budget, and early-warning plan from verified results. | Do not fabricate missing rates or expected benefits. |
| 4. Dashboard | Dashboard Engineer (`agents/04-dashboard-engineer.md`) | Static dashboard, Vercel API route, aggregate-only public views, and deployment instructions. | **Implemented locally.** Needs Vercel env vars and deployment; reconcile results after source data is imported. |
| 5. Independent QA | QA Reviewer (`agents/05-qa-reviewer.md`) | Test date boundaries, event outcomes, denominators, staffing, costs, budget, and dashboard reconciliation. | Record and resolve or disclose findings. |
| 6. Report and presentation | Report Producer (`agents/06-report-presentation.md`) | Produce the final report/evidence and presentation from QA-approved results. | Do not publish unverified metrics or claims. |
