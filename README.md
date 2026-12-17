# CarryBee Assessment

This repository contains source data and working materials for the Delivery - On The Go data analyst assessment.

## Repository layout

- `data/raw/` — supplied source CSVs, preserved without edits.
- `data/processed/` — reserved for reproducible derived datasets.
- `data/exports/` — reserved for exported analysis results.
- `sql/` — SQL analysis, with `migrations/` and `validation/` subfolders.
- `scripts/` — reproducible inspection, ingestion, validation, and verification scripts.
- `deliverables/` — assessment brief and future reports, dashboard, presentation, and SQL results.
- `docs/` — data discovery and analysis assumptions.
- `tests/` — automated checks.
- `agents/` and `prompts/` — existing assessment workflow materials, retained at their original paths.

## Data inspection and validation

Requires Python 3.8+ for the standard-library inspection and validation scripts:

```powershell
python -m scripts.inspect_data
python -m scripts.validate_data
python -m unittest discover -s tests -v
```

The validation and inspection scripts read `data/raw/` only; they do not clean, rewrite, or upload source files.

## Supabase ingestion

The Supabase project has no assessment tables. `sql/assessment_raw_schema.sql` proposes a private, RLS-enabled raw schema; it is review-only and has not been applied. Do not execute it or load data until the schema and write operation are explicitly approved.

After approval, use a Python 3.10+ environment for the pinned Psycopg dependency:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-ingest.txt
```

Set `CARRYBEE_DATABASE_URL` in the current terminal from a secure source without echoing it, then preflight:

```powershell
python -m scripts.ingest_data
```

The loader refuses non-empty target tables and runs all six parameterized insert batches in one transaction. Only after explicit approval, and after applying the reviewed schema separately, run:

```powershell
python -m scripts.ingest_data --load --confirm-write
```

The loader never executes schema DDL, prints the connection string, truncates tables, or overwrites existing rows. It verifies database row counts against validated source counts before committing.

## Current assessment status

The local CSV validation and data-layer workflow are implemented. Q1–Q7 analysis, dashboard, report, presentation, and SQL result exports remain future work. Salary and policy inputs are still missing, so cost-dependent conclusions remain blocked. See [docs/agent-discovery.md](docs/agent-discovery.md), [docs/data_dictionary.md](docs/data_dictionary.md), [docs/data_quality_report.md](docs/data_quality_report.md), and [docs/assumptions.md](docs/assumptions.md).
