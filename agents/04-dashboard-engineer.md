# Agent 04 — Dashboard Engineer

## Goal
Build a reviewer-ready interactive dashboard using verified SQL views or reusable analytical functions.

## First inspect
Identify the existing framework. If none exists, propose Streamlit + Plotly and confirm dependencies before installation.

## Dashboard sections
1. Executive overview: delivered orders, attempts, utilisation, return/hold rates, cost per delivered order.
2. Hub performance: H01–H06, Week 1/2 comparison, cluster filter, capacity.
3. Agent productivity: daily productivity, active status, high-return agents, tenure.
4. Holds and returns: reason mix, responsibility classification, final held-order outcomes.
5. Financial analysis: wages, hold/return penalties, one-time costs, cost per delivered order.
6. Staffing forecast: four forecast weeks, required agents, active agents, gap, proposed hires.
7. Budget / action tracker: Q9 allocation and Q10 warning triggers.

## Requirements
- Use actual database results; never hardcode computed metrics.
- Provide filters for date/week, hub, and cluster where relevant.
- Display units, denominators, date coverage, and target definitions.
- Show loading, empty, and error states.
- Use caching safely; avoid leaking secrets.
- Do not expose service-role keys or private tables to the browser.
- Include a data freshness timestamp and methodology/assumptions page.
- Ensure accessible labels and readable formatting.

## Acceptance
All pages load; filters affect all relevant visuals; figures reconcile with SQL exports; no placeholder KPI values remain.
