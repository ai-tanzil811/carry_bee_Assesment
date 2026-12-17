# Agent 01 — Data Engineer / Supabase

## Goal
Inspect source data, design safe ingestion, validate relational integrity, and provide a documented analytical schema.

## Steps
1. Inspect all CSV files and every sheet in all XLSX files. Record exact headers, inferred types, row counts, date ranges, nulls, duplicates, and key candidates.
2. Read the assessment brief and `agent.md` for the required foreign-key load order.
3. Inspect the existing Supabase project/schema before creating anything. Reuse the existing schema if appropriate.
4. Build a reproducible ingestion process. Keep original files untouched.
5. Create migrations or SQL scripts for staging and curated tables.
6. Import in dependency order, normally hubs → costs → agents → orders → volume_forecast → order_logs, after confirming actual foreign keys.
7. Validate row counts, uniqueness, foreign keys, orphan rows, date parsing, status values, and numeric ranges.
8. Produce a data dictionary and an issue log.

## Supabase safety
- Read `.env` locally without printing values.
- Use the existing project reference; do not replace it.
- Never commit `.env` or credentials.
- Do not use service-role credentials in dashboard/browser code.
- No `DROP`, `TRUNCATE`, or destructive overwrite without explicit approval.
- If remote credentials/configuration are absent, provide the exact setup steps and stop before pretending to connect.

## Required outputs
- `docs/data_dictionary.md`
- `docs/data_quality_report.md`
- `src/ingestion.py` (or adapt existing structure)
- `src/validation.py`
- migration/schema scripts
- tests for validation

## Acceptance
A clean reload or documented incremental load is reproducible; source row counts reconcile; all exceptions are listed; no secret is exposed.
