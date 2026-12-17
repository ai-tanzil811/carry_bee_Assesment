# Data Dictionary

## Source tables

The dictionary describes the six supplied CSVs. Types are inferred from the complete files and the assessment brief; the source files remain unchanged. The proposed PostgreSQL schema is in `sql/assessment_raw_schema.sql` and has **not** been applied.

| Source CSV / proposed table | Columns and inferred types | Key and relationship | Nullability |
|---|---|---|---|
| `hubs.csv` / `assessment_raw.hubs` | `hub_id` text; `hub_name` text; `cluster` text | PK `hub_id` | All fields populated |
| `agents.csv` / `assessment_raw.agents` | `agent_id` text; `agent_name` text; `hub_id` text; `salary_type` text; `joining_date` date; `active_status` text | PK `agent_id`; `hub_id` → hubs | All fields populated |
| `orders.csv` / `assessment_raw.orders` | `order_id` text; `hub_id` text; `created_at` timestamp without time zone; `final_status` text; `cod_amount` numeric; `delivery_charge` numeric | PK `order_id`; `hub_id` → hubs | All fields populated |
| `order_logs.csv` / `assessment_raw.order_logs` | `log_id` text; `order_id` text; `agent_id` text; `status` text; `hold_reason` text; `event_time` timestamp without time zone; `attempt_no` integer | PK `log_id`; `order_id` → orders; `agent_id` → agents | `hold_reason` is blank for non-Hold events; other fields populated |
| `costs.csv` / `assessment_raw.costs` | `what` text; `amount_bdt` numeric; `when_charged` text | PK candidate `what` (unique in supplied file) | All fields populated |
| `volume_forecast.csv` / `assessment_raw.volume_forecast` | `hub_id` text; `week_start` date; `week_end` date; `expected_orders` integer | Composite PK `(hub_id, week_start)`; `hub_id` → hubs | All fields populated |

Timestamps in the brief use local-looking `YYYY-MM-DD HH:MM:SS` values without timezone offsets. Store them as `timestamp without time zone` to preserve the supplied representation; do not attach an invented timezone.

## Observed categorical values

- `agents.salary_type`: `Fixed`, `Variable`
- `agents.active_status`: `Active`, `Inactive`
- `orders.final_status`: `Delivered`, `Hold`, `Returned`
- `order_logs.status`: `Assigned`, `Delivered`, `Hold`, `Returned`
- `order_logs.hold_reason`: `Address Incomplete`, `Agent Time Shortage`, `Customer Rescheduled`, `Customer Unreachable`, `Late Dispatch`, `Not Attempted`

The brief describes `agent_salary` and `rules` tabs in the cost workbook, but those sources were not present. No tables for them are inferred or created.
