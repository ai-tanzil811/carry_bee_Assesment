# CarryBee Assessment — Repository Agent Instructions

## Mission
Complete the Data Analyst Technical Assessment for the courier/delivery business in this repository. Deliver auditable SQL analysis, defensible business recommendations, an interactive dashboard, a concise report, and a presentation.

## Start here — mandatory
1. Read `agent.md`, `Data Analyst Technical Assessment.md`, every supplied dataset, workbook, and existing project document.
2. Inventory the repository before editing. Identify existing code, schemas, data files, SQL, dashboards, and deliverables.
3. Create or update `docs/agent-discovery.md` with:
   - files found and their purpose;
   - exact CSV/XLSX sheet names and column names;
   - row counts, date ranges, null counts, duplicate keys;
   - existing Supabase configuration (names only; never print secret values);
   - gaps, ambiguities, and assumptions requiring confirmation.
4. Do not overwrite or delete existing user work. Prefer small, reviewable changes.
5. If an essential detail is unavailable, document it and ask one focused question rather than fabricating it.

## Assessment priorities
Use the weighting in the assessment brief as the source of truth. Current known priorities:
- SQL questions Q1–Q7: 15%
- Strategic analysis Q8–Q10: 50%
- Dashboard: 25%
- Presentation: 10%

Do not optimize only for code volume. The strategic recommendations must be traceable to verified analysis.

## Known business rules — verify against source files
These are working rules from the supplied assessment context. Confirm them against the repository's assessment brief and workbook before implementation:
- Week 1: 2026-10-13 to 2026-10-19.
- Week 2: 2026-10-20 to 2026-10-26.
- Forecast horizon: 2026-10-27 to 2026-11-23, four weeks.
- Q10 early-warning period: 2026-10-27 to 2026-11-09.
- Standard capacity: 40 attempts per agent per day.
- Planning target: 85% utilisation, or 34 attempts per agent per day.
- Active agents are assumed available seven calendar days per week only if the brief confirms this.
- Hold penalty: BDT 30 per hold.
- Return penalty: BDT 55 per return.
- Hiring fee: BDT 5,000 one-time per agent.
- Transfer fee: BDT 2,000 one-time per agent.
- Hold-reduction programme: BDT 15,000 one-time per hub.
- Fixed salary working assumption: BDT 650 per working day; verify salary workbook/rules.
- Variable pay: daily allowance plus per-delivery allowance; obtain exact rates from workbook/rules.

If the workbook or assessment brief conflicts with this list, the source document wins. Record the conflict in `docs/assumptions.md`.

## Data and metric rules
- Preserve raw source files. Never silently clean or modify them.
- Keep raw, staging, and analytical layers separate.
- Use explicit date boundaries and timezone handling.
- Avoid double-counting event-level logs as unique orders.
- For final order outcomes, select the latest chronological event per order; do not count every historical Hold as a final outcome.
- Distinguish attempt-based return ratio from unique-order return rate. State the denominator in every chart/table.
- Calculate utilisation as attempts divided by available agent capacity. Show the capacity denominator and treatment of inactive agents.
- Forecast required attempts using an empirically measured attempts-per-order factor from historical data; do not assume one order equals one attempt.
- Calculate staffing from the planning target (if confirmed): `CEILING(required_attempts / (34 * operating_days))`.
- Calculate cost per delivered order as attributable costs divided by delivered orders. Explicitly define included cost categories and allocation method.
- Missing salary/rule inputs must be marked as missing or estimated; never invent them.

## Supabase and security

1. Discover and use the connected Supabase MCP tools.
2. Inspect existing projects, schemas, tables, columns, relationships, and row counts before creating anything.
3. Verify whether assessment datasets have already been imported.
4. Reuse existing tables and schemas whenever appropriate.
5. Execute read-only inspection queries first.
6. Use MCP for database operations when supported.
7. Do not create a second Supabase project or unnecessarily configure another connection.
8. Do not expose credentials, API keys, or connection strings.
9. Never DROP, TRUNCATE, or overwrite existing data without explicit human approval.
10. Before executing migrations or write operations, explain the changes and request approval.

### Required initial inspection
- List available schemas.
- Inspect all existing tables.
- Inspect columns and data types.
- Identify primary and foreign keys.
- Check table row counts.
- Check whether all assessment datasets are present.
- Identify missing or inconsistent data.

### Important
MCP connection availability does not automatically mean every
VS Code agent can access it. Use the MCP tools exposed to the
current agent, and report if a tool is unavailable.


## Engineering standards
- Inspect before installing dependencies. Reuse the existing stack if one exists.
- Python: use a virtual environment, type sensible functions, handle errors, and keep transformations reproducible.
- SQL: use readable CTEs, explicit aliases, stable ordering, and comments for non-obvious business logic.
- Dashboard: use cached queries where appropriate, show loading/error/empty states, and label units and denominators.
- Tests: add tests for metric calculations, date boundaries, latest-event logic, staffing rounding, and budget constraints.
- Do not hardcode computed business results in dashboard components.
- Do not claim a deployment succeeded unless the deployment tool reports success and the URL is checked.

## Required deliverables
Adapt existing names/locations rather than creating duplicates:
- `docs/agent-discovery.md`
- `docs/assumptions.md`
- `sql/` scripts or equivalent SQL views for Q1–Q7
- reproducible Python analysis/validation code
- dashboard source code
- `reports/strategic_memo.md` covering Q8–Q10
- `reports/` containing exported tables/charts and report evidence
- `presentation/` executive presentation
- tests and a README with setup/run instructions

## Definition of done
- Every assessment question maps to a query, analysis, or report section.
- All metrics can be reproduced from source data.
- SQL results are cross-checked with Python or independent calculations.
- Assumptions and limitations are explicit.
- Recommendations include costs, benefits, risks, and triggers.
- Dashboard filters and displayed values work against the actual database.
- Tests pass, or failures are documented with reason.
- README enables a reviewer to reproduce the work.
- No secrets or private data are committed.

## Agent workflow
Work in stages. At the end of each stage, report:
1. files inspected/created/modified;
2. commands run;
3. tests and results;
4. assumptions or unresolved issues;
5. exact next action.

Do not start all work simultaneously. The orchestrator coordinates specialist agents and integrates their output.
