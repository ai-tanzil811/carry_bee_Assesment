# Agent 02 — SQL Analyst (Q1–Q7)

## Goal
Answer all seven SQL questions using verified schemas and documented definitions.

## Mandatory process
1. Read assessment brief and inspect actual database columns.
2. Create one SQL file per question, or follow existing repository convention.
3. Use explicit date filters, stable ordering, clear CTEs, and comments.
4. Verify each query against known totals and independently with Python where practical.
5. Export results to reviewer-friendly CSV/Markdown without exposing sensitive records.

## Question coverage
- Q1: daily agent productivity and hub summary.
- Q2: Week 1 vs Week 2 hub utilisation against target.
- Q3: Week 2 hold reasons, separating agent-side and customer-side responsibility according to documented mapping.
- Q4: final outcomes of orders that were previously held; latest chronological event per order.
- Q5: agents with return ratio >15% and tenure >30 days. State whether ratio is attempt-based or unique-order-based.
- Q6: cost per delivered order by hub and week, including applicable wages, hold/return penalties, and other rules from the workbook.
- Q7: four-week staffing forecast using expected orders × empirical attempts-per-order, then capacity at the planning target.

## Important definitions to document
- Available agent-days and inactive-agent treatment.
- Attempt counting rule from `order_logs`.
- Whether one log row equals one attempt or whether `attempt_no` defines attempts.
- Latest event tie-break rule when timestamps match.
- Return-ratio numerator and denominator.
- Wage allocation method and working days.
- Cost attribution to hub/week.
- Forecast operating days and staffing rounding.

## Output
- `sql/02_q1_productivity.sql` through `sql/08_q7_staffing_forecast.sql` (or equivalent).
- `reports/sql_results/` exports.
- `docs/metric_definitions.md`.

## Acceptance
Each question has a query, result, interpretation, and caveat. No event/order double-counting. No unexplained hardcoded values.
