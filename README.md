# CarryBee Assessment

This repository contains the complete Data Analyst Technical Assessment for **Delivery — On The Go**, a courier/delivery business.

## Repository Layout

```
.
├── agents/                     # Agent instruction files
│   └── 03-business-analyst.md  # Q8-Q10 requirements
├── data/
│   └── raw/                    # Source CSV files (immutable, preserved without edits)
│       ├── agents.csv          # 64 agents (63 active, 1 inactive)
│       ├── hubs.csv            # 6 hubs across 3 clusters
│       ├── orders.csv          # 22,789 orders (Week 1-2)
│       ├── order_logs.csv      # 51,190 order events
│       ├── volume_forecast.csv # 4-week forecast × 6 hubs
│       └── costs.csv           # 5 cost types
├── deliverables/
│   ├── dashboard/              # Dashboard deployment instructions
│   ├── presentation/           # Executive presentation (8 slides)
│   │   └── executive_presentation.html
│   └── sql_results/            # Q1-Q7 CSV outputs
├── src/
│   └── index.html              # Interactive frontend served by Vercel
├── api/
│   └── dashboard.js            # Vercel API proxy for aggregate views
├── docs/
│   ├── agent-discovery.md      # Repository inventory & data profile
│   ├── assumptions.md          # Documented gaps & assumptions
│   ├── data_dictionary.md      # Schema, PK/FK, categorical values
│   ├── data_quality_report.md  # Quality checks & FK integrity
│   └── requirements-traceability.md  # Assessment→deliverable matrix
├── reports/
│   └── strategic_memo.md       # Q8-Q10 analysis (main strategic report)
├── scripts/
│   ├── data_contract.py        # Pydantic schemas & validators
│   ├── inspect_data.py         # Data profiling
│   ├── validate_data.py        # Quality checks
│   ├── ingest_data.py          # SQLite ingestion
│   ├── run_sql_analysis.py     # Q1-Q7 execution (v1)
│   ├── run_sql_analysis_v2.py  # Q1-Q7 execution (v2, fixed)
│   ├── run_sql_analysis_v3.py  # Q1-Q7 execution (v3, with cost fixes)
│   └── create_db.py            # SQLite schema creation
├── sql/
│   ├── 01_q1_daily_productivity.sql
│   ├── 02_q2_hub_utilisation.sql
│   ├── 03_q3_hold_reasons_summary.sql
│   ├── 04_q4_held_orders_outcome.sql
│   ├── 05_q5_high_return_agents.sql
│   ├── 06_q6_cost_per_delivered_order.sql
│   ├── 07_q7_staffing_forecast.sql
│   ├── assessment_raw_schema.sql  # Current private raw schema definition
│   └── dashboard_views.sql        # Public, aggregate-only dashboard contract
├── supabase/
│   ├── config.toml                # Supabase CLI project configuration
│   └── migrations/                # Versioned database migrations
├── tests/
│   └── test_metrics.py         # Metric calculation tests
├── .mcp.json                   # Supabase MCP config (no secrets)
├── requirements-ingest.txt     # Python dependencies
├── AGENTS.md                   # Project instructions (repo constitution)
└── VSCODE_RUNBOOK.md           # VS Code setup guide
```

## Quick Start

### Prerequisites
- Python 3.10+
- Git

### Installation

```bash
cd data_Analysis_ashraful_islam_tanzil

python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install -r requirements-ingest.txt
```

### Run Data Validation & Ingestion

```bash
# Profile raw data
python scripts/inspect_data.py

# Run quality checks (FK integrity, date ranges, categorical values)
python scripts/validate_data.py

# Ingest into SQLite (creates analysis.db)
python scripts/ingest_data.py
```

### Run SQL Analysis (Q1–Q7)

```bash
# Execute all 7 questions, export CSVs to deliverables/sql_results/
python scripts/run_sql_analysis_v3.py
```

### View Dashboard locally

```bash
# Serve the static page; the Supabase-backed API requires Vercel
python -m http.server 8080 --directory src
```

The Supabase-backed dashboard API runs on Vercel. Configure `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` in Vercel; see `deliverables/dashboard/README.md`.

### View Presentation

```bash
open deliverables/presentation/executive_presentation.html
```

### Run Tests

```bash
pytest tests/test_metrics.py -v
```

---

## Key Business Rules (Verified)

| Rule | Value | Source |
|------|-------|--------|
| Week 1 | 2026-10-13 to 2026-10-19 | Assessment brief |
| Week 2 | 2026-10-20 to 2026-10-26 | Assessment brief |
| Forecast horizon | 2026-10-27 to 2026-11-23 (4 weeks) | volume_forecast.csv |
| Early-warning period | 2026-10-27 to 2026-11-09 | Assessment brief |
| Standard capacity | 40 attempts/agent/day | Assessment brief |
| Planning target | 85% utilisation = 34 attempts/agent/day | Assessment brief |
| Operating days/week | 7 calendar days | Assessment brief |
| Hold penalty | BDT 30 per hold | costs.csv |
| Return penalty | BDT 55 per return | costs.csv |
| Hiring fee | BDT 5,000 one-time/agent | costs.csv |
| Transfer fee | BDT 2,000 one-time/agent | costs.csv |
| Hold-reduction programme | BDT 15,000 one-time/hub | costs.csv |
| Fixed salary | BDT 650/working day | Assumption (verified in brief) |
| Variable pay | Daily allowance + per-delivery | **MISSING** — see assumptions.md |

---

## Assessment Deliverables Status

| Component | Weight | Status | Location |
|-----------|--------|--------|----------|
| Q1–Q7 SQL | 15% | ✅ Complete | `sql/01-07_*.sql`, `deliverables/sql_results/` |
| Q8 Hiring Evaluation | 50% (part) | ✅ Complete | `reports/strategic_memo.md` §Q8 |
| Q9 Budget Allocation | 50% (part) | ✅ Complete | `reports/strategic_memo.md` §Q9 |
| Q10 Risk Register | 50% (part) | ✅ Complete | `reports/strategic_memo.md` §Q10 |
| Dashboard | 25% | Implemented locally; Vercel deploy and data import pending | `src/`, `api/` |
| Presentation | 10% | ✅ Complete | `deliverables/presentation/executive_presentation.html` |
| Tests | — | ✅ Complete | `tests/test_metrics.py` |

---

## Reproducing Key Results

### Q1: Daily Productivity per Hub
```sql
-- Runs in run_sql_analysis_v3.py
-- Output: deliverables/sql_results/q1_daily_productivity_sample.csv
```

### Q2: Hub Utilisation (Week 1 vs Week 2)
| Hub | Week 1 | Week 2 | Δ |
|-----|--------|--------|---|
| H01 | 68.75% | 88.64% | +19.89pp |
| H02 | 53.47% | 56.17% | +2.70pp |
| H03 | 67.89% | 90.80% | +22.91pp |
| H04 | 77.10% | 95.87% | +18.77pp |
| H05 | 65.68% | 71.49% | +5.81pp |
| H06 | 74.21% | 80.36% | +6.15pp |

### Q3: Hold Reasons (Week 2)
- H03 Riverside: 874 holds (13.62% agent-side) — **highest absolute**
- H04 Hillcrest: 182 holds (5.49% agent-side) — **lowest agent-side share**

### Q4: Held Orders → Final Outcome (Week 2)
- H03: 76.27% delivered (lowest)
- H02: 89.47% delivered (highest)

### Q5: High-Return Agents (>15% return ratio, >30 days tenure)
| Agent | Hub | Return Ratio |
|-------|-----|--------------|
| A1045 Belis Rowntree | H05 | 28.06% |
| A1046 Coris Halvorsen | H05 | 23.16% |
| A1047 Wenian Vantell | H05 | 18.95% |

### Q6: Cost per Delivered Order (Week 2)
| Hub | Cost (BDT) |
|-----|------------|
| H04 Hillcrest | **25.19** (best) |
| H01 Greenfield | 25.46 |
| H06 Westwood | 27.87 |
| H02 Lakeview | 37.77 |
| H05 Brookside | 38.54 |
| H03 Riverside | **46.24** (worst) |

### Q7: Forecast Staffing Gaps (Avg/Week)
| Hub | Gap | Interpretation |
|-----|-----|----------------|
| H01 | +2.25 | Needs ~2-3 hires |
| H02 | -3.00 | Surplus 3 agents |
| H03 | -1.00 | Surplus 1 agent |
| H04 | +2.25 | Needs ~2-3 hires |
| H05 | -1.00 | Surplus 1 agent |
| H06 | +0.25 | Marginal (Week 3 only) |

---

## Strategic Recommendations Summary (Q8–Q10)

### Q8: Hiring Decision
| Hub | Decision | Rationale |
|-----|----------|-----------|
| **H04 Hillcrest** | **APPROVE +2** | 95.87% utilisation, +18.77pp W1→W2, gap +2.25/wk |
| **H01 Greenfield** | **APPROVE +1** | 88.64% utilisation, +19.89pp W1→W2, gap +2.25/wk |
| **H02 Lakeview** | **TRANSFER -1** | 56.17% utilisation, surplus -3/wk |
| **H03 Riverside** | **HOLD-REDUCTION** | Surplus -1/wk, 874 holds (customer-side), 76.27% held→delivered |
| **H05 Brookside** | **DECLINE** | Surplus -1/wk, but 3 high-return agents need coaching |
| **H06 Westwood** | **MONITOR** | Marginal Week 3 gap only |

**Total: 3 hires + 1 transfer + 1 hold-reduction programme** (not 8 hires)

### Q9: BDT 70,000 Budget Allocation
| Line Item | Amount (BDT) |
|-----------|-------------|
| Hiring fees (2 × 5,000) | 10,000 |
| Transfer fee (1 × 2,000) | 2,000 |
| Hold-reduction (H03) | 15,000 |
| Month 1 fixed salary (2 × 28 × 650) | 36,400 |
| **Committed** | **63,400** |
| Variable pay reserve | 6,600 |
| **Total** | **70,000** |

**Expected Returns:** ~5,712 added delivery slots/month, ~BDT 45,600/month penalty avoidance, ~2.25× Month 1 ROI

### Q10: Early-Warning KPI Triggers (2026-10-27 to 2026-11-09)

| KPI | Green | Yellow | Red |
|-----|-------|--------|-----|
| Utilisation | ≤85% | 85-90% | >90% |
| New hire output | ≥24 att/day | 17-23 | <17 |
| Agent-side holds | ≤10% | 10-15% | >15% |
| Volume vs forecast | ±10% | +10-20% | >20% |
| Budget | ≤70,000 | 70-75k | >75k |
| Return ratio | ≤15% all | 1-2 agents 15-20% | Any >20% |

**Decision Gate:** 2026-11-09 — Green=continue, Yellow=mitigate, Red=pivot

---

## Known Gaps & Assumptions

Documented in `docs/assumptions.md`:

1. **Variable pay rates missing** — agent_salary tab and rules tab from cost_sheet.xlsx not provided
2. **Q6/Q8/Q9 cost conclusions are estimates** — variable pay marked as "TBD" in memo
3. **Transfer feasibility unconfirmed** — agent willingness, commute not assessed
4. **Forecast based on 2 weeks only** — no seasonality/holiday data
5. **Hold-reduction effectiveness unproven** — 30% assumption from industry benchmark

---

## Supabase Integration

The configured Supabase MCP connection is active. The private `assessment_raw` schema and public aggregate-only dashboard views are applied; source data has not yet been imported. The dashboard API reads only the allowlisted public views. Raw agent/order records remain unavailable to anonymous users.

The local CSV loader requires `CARRYBEE_DATABASE_URL`, configured securely in the Python execution environment. Never paste the URI into chat or commit it. The Vercel dashboard requires `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` as project environment variables; never use a service-role or secret key in Vercel client code.

---

## Development Notes

### SQL Style
- Readable CTEs with explicit aliases
- `ROW_NUMBER()` for latest-event-per-order logic
- Explicit date boundaries (no relative dates)
- Comments for non-obvious business logic

### Dashboard
- Pure HTML/JS with Chart.js (no build step)
- Uses a Vercel API route and allowlisted aggregate Supabase views
- Does not expose agent identifiers, order identifiers, COD values, or service-role credentials
- Shows an empty state until source data is imported
- Cost per delivered order remains hidden until the missing salary/rules inputs are available

### Testing
- `tests/test_metrics.py` covers:
  - Data contract validation
  - Date boundary enforcement
  - Latest-event logic (no double-counting holds)
  - Utilisation formula (34 attempts/agent/day target)
  - Staffing CEILING rounding
  - Budget constraint (≤70,000)
  - Attempts-per-order empirical factor
  - Cost per delivered order categories
  - FK integrity
  - Return ratio denominator (attempt-based)

---

## License & Attribution

Assessment completed for CarryBee Data Analyst Technical Assessment.
All analysis based on provided datasets; no external data used.

**Co-Authored-By: Claude Code <noreply@anthropic.com>**