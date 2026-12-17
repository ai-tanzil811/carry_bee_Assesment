# Data Quality and Integrity Report

## Source profile

| File | Rows | Blank fields | Date coverage | Duplicate primary/composite key groups |
|---|---:|---|---|---:|
| `agents.csv` | 64 | None | `joining_date`: 2024-01-05 to 2026-10-06 | 0 (`agent_id`) |
| `costs.csv` | 5 | None | No date column | 0 (`what`) |
| `hubs.csv` | 6 | None | No date column | 0 (`hub_id`) |
| `orders.csv` | 22,789 | None | `created_at`: 2026-10-13 06:00:00 to 2026-10-26 09:29:00 | 0 (`order_id`) |
| `order_logs.csv` | 51,190 | `hold_reason`: 48,148 | `event_time`: 2026-10-13 08:00:00 to 2026-10-26 20:18:00 | 0 (`log_id`) |
| `volume_forecast.csv` | 24 | None | 2026-10-27 through 2026-11-23 | 0 (`hub_id`, `week_start`) |

There are no fully duplicated rows. Blank `hold_reason` values are expected on non-Hold events; all 3,042 Hold events have a reason, and no non-Hold event has one.

All records have the expected field count, and no non-empty field has leading or trailing whitespace.

## Integrity checks

- Candidate foreign-key orphan rows: 0 for `agents.hub_id → hubs.hub_id`, `orders.hub_id → hubs.hub_id`, `order_logs.order_id → orders.order_id`, `order_logs.agent_id → agents.agent_id`, and `volume_forecast.hub_id → hubs.hub_id`.
- Observed `order_logs.attempt_no` range: 1–3.
- Forecast contains the four 7-day windows stated in the brief, from 2026-10-27–2026-11-02 through 2026-11-17–2026-11-23.
- All supplied order monetary values and cost amounts parse as non-negative numeric values.
- No workbook was available; the salary and policy tables are absent.

## Database status and disposition

Supabase MCP inspection found no assessment tables in `public`. After explicit approval, migration `20261217203342` created the private `assessment_raw` schema and six target tables; all are currently empty. Existing `auth`, `realtime`, `storage`, and `vault` schemas contain Supabase-managed tables and were not modified. The supplied datasets have not been imported.

The schema is RLS-enabled, and checks verified that `anon` and `authenticated` have no table SELECT privilege. The applied migration is recorded at `sql/migrations/20261217203342_create_assessment_raw_schema.sql`; `sql/assessment_raw_schema.sql` is the current schema definition. No data rows have been loaded.

`python -m scripts.validate_data` returned `valid: true` with no issues. All five focused tests passed. The loader's default preflight also passed. Its write guard rejects `--load` unless `--confirm-write` is also provided. A direct PostgreSQL URL is not present in the local environment, which currently prevents the file-based loader from connecting.

## Reproduce locally

From the repository root:

```powershell
python -m scripts.inspect_data
python -m scripts.validate_data
python -m unittest discover -s tests -v
```

The validation command reports schema, null, type, status, primary-key, foreign-key, and forecast-window issues without printing source records.
