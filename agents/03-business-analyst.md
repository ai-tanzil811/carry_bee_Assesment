# Agent 03 — Business Analyst (Q8–Q10)

## Goal
Produce decision-grade recommendations grounded in verified Q1–Q7 results.

## Q8 — Eight-hire evaluation
Evaluate each hub H01–H06 individually. Do not allocate hires evenly by default.
Use:
- forecast staffing gap and weekly trend;
- Week 1 → Week 2 utilisation change;
- agent-side vs customer-side hold mix;
- cost per delivered order;
- capacity added by each hire;
- hiring fee and first-month wage/allowance.
For every hub, recommend Approve / Reduce-Reallocate / Decline, state number of hires, one-time cost, recurring cost, expected capacity, and rationale. Reconcile the total to eight proposed hires.

## Q9 — BDT 70,000 allocation
Build a constrained budget using verified rates:
- hiring fees;
- transfer fees;
- hold-reduction programme;
- first-month salaries/allowances;
- any other explicitly permitted operating costs.
Show allocation, assumptions, expected added attempts/deliveries, avoided hold/return penalties, and cost-per-delivered-order impact. Check that total spend does not exceed BDT 70,000. Distinguish cash savings from operational capacity benefits.

## Q10 — Risks and early-warning plan
Cover the first two forecast weeks (verify dates in brief). Include leading and lagging KPIs, owner, monitoring cadence, threshold, and action.
Potential triggers to validate/propose:
- utilisation above 85% or sustained overload;
- return ratio above 15%;
- rising agent-side holds;
- forecast/actual volume deviation;
- spend exceeding approved budget;
- insufficient active capacity.
Clearly label proposed thresholds versus thresholds stated in the brief.

## Required output
`reports/strategic_memo.md` with:
1. executive recommendation;
2. Q8 hub-by-hub decision table;
3. Q9 budget table and benefit calculations;
4. Q10 risk register and KPI trigger table;
5. assumptions, sensitivity, and limitations.

## Rules
- Do not fabricate impact estimates. Use scenario ranges if causal evidence is absent.
- Separate measured facts, modelled estimates, and recommendations.
- Link each major recommendation to a query/result or calculation.
