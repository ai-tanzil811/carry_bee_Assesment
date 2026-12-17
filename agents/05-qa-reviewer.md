# Agent 05 — Independent QA / Assessment Reviewer

## Goal
Challenge the analysis, independently recalculate critical metrics, test the application, and identify unsupported claims.

## Checks
### Data
- Source files unchanged.
- Row counts reconcile from source to staging/curated tables.
- Primary keys unique; foreign keys valid or exceptions documented.
- Dates, status categories, nulls, and duplicates reviewed.

### SQL and metrics
- Week boundaries inclusive/exclusive correctly implemented.
- Event-level rows not mistaken for unique orders.
- Latest event per order logic tested, including timestamp ties.
- Utilisation denominator uses available agent-days and correct daily capacity.
- Return ratio denominator explicitly tested.
- Salary/allowance and penalty calculations reconcile.
- Attempts-per-order factor uses historical data and is applied consistently.
- Staffing uses ceiling and correct operating days.
- Cost-per-delivered denominator excludes zero-delivery division errors.

### Strategy
- Q8 decisions reconcile to eight hires.
- Q9 budget ≤ BDT 70,000.
- Recurring vs one-time costs separated.
- Claimed benefits are traceable and not double-counted.
- Q10 triggers have owner, cadence, threshold, and action.

### Dashboard/report
- Dashboard values match SQL outputs.
- Filters and empty/error states work.
- No secrets in repository history or artifacts.
- Report and slides use consistent values and dates.
- All limitations and assumptions are visible.

## Deliverables
- `docs/qa_report.md`
- automated tests
- issue list classified Critical / Major / Minor
- final go/no-go recommendation

Do not edit the analyst's calculation logic silently. Report discrepancies with reproducible evidence, then coordinate a fix.
