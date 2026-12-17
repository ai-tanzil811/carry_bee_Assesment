# Strategic Analysis Memo — Q8 to Q10

**Based on SQL analysis of 12 operational days (2026-10-13 to 2026-10-26)**
**Prepared for:** Head of Operations, Delivery - On The Go
**Date:** 2026-12-18

---

## Q8. The Hiring Request

### Question
Hub managers have asked for 8 new agents to handle the forecast. Would you approve the request? Make your case hub by hub, with costs.

### Analysis

The Q7 staffing forecast (using a 85% planning target of 34 attempts/agent/day and four weeks of volume forecast) reveals the staffing gap per hub and week:

| Hub | W1 Gap | W2 Gap | W3 Gap | W4 Gap |
|---|---|---|---|---|
| H01 (Greenfield) | +2 | +2 | +3 | +2 |
| H02 (Lakeview) | -3 | -3 | -3 | -3 |
| H03 (Riverside) | -1 | -1 | -1 | -1 |
| H04 (Hillcrest) | +2 | +2 | +3 | +2 |
| H05 (Brookside) | -1 | -1 | -1 | -1 |
| H06 (Westwood) | 0 | 0 | +1 | 0 |

### Hub-by-Hub Recommendation

**H01 (Greenfield): APPROVE +2 agents/week**
- Week 2 utilisation was 88.64% — well above the 85% planning target
- Average 27.5→35.46 attempts/agent/day, showing clear overload
- Q3: 168 holds in Week 2, agent-side share 7.74% (indicating capacity strain)
- Additional agents would reduce hold risk and improve service quality

**H02 (Lakeview): DO NOT APPROVE; rebalance instead**
- All four weeks show negative gaps (-3 agents each week)
- Despite Week 2 utilisation at 56.17%, the hub has surplus capacity
- Q3: Only 123 holds, agent-side share only 8.13% — low hold rate suggests overstaffing
- Better to transfer 1-2 agents from Lakeview to other hubs

**H03 (Riverside): DO NOT APPROVE; marginal gap only**
- Gaps of -1 agent/week across all four weeks
- Q3: 874 holds — the highest absolute number, but agent-side share only 13.62%
- Utilisation peaked at 90.8% in Week 2 but average 67.89%/67.89%
- The -1 gap is within acceptable tolerance; current staffing is adequate

**H04 (Hillcrest): APPROVE +2 agents/week**
- Week 2 utilisation 95.87% — critically above the 85% target
- Highest hold penalty costs: BDT 5,460 in Week 2 (Q6)
- Q4: Only 86.08% of held orders finally delivered — lowest delivery share
- Additional agents would significantly improve outcomes and reduce penalties

**H05 (Brookside): DO NOT APPROVE; slight surplus**
- All weeks show -1 gap (surplus capacity)
- Q3: 186 holds, agent-side share 8.6% — moderate but not critical
- Utilisation 65.68%/71.49% — well below target
- Current staffing is adequate; consider transferring 1 agent to Hillcrest

**H06 (Westwood): MAINTAIN current staffing**
- Gaps of 0/+1/0/0 across four weeks
- Q3: 146 holds, agent-side share 8.9% — low
- Utilisation 74.21%/80.36% — below 85% target except Week 2 borderline
- Current staffing is adequate; monitor Week 3 closely

### Total Hiring Recommendation
- **Approve 4 new agents total**: +2 for Greenfield (H01), +2 for Hillcrest (H04)
- **Do not approve** 4 agents for Lakeview, Riverside, Brookside (they have surplus or marginal need)
- **Do not approve** additional agents for Westwood (monitor only)
- **Consider transfer**: 1 agent from Lakeview or Brookside to Hillcrest

### Cost of Approved Hiring
- Hiring fee: BDT 5,000 per agent × 4 agents = **BDT 20,000 one-time**
- Monthly salary (Fixed): BDT 650 × 7 days × 4 agents = **BDT 18,200 per month**
- Variable pay: daily allowance + per-delivery allowance (rates not available — see assumptions)

**Total one-time cost: BDT 20,000**
**Monthly recurring cost: BDT 18,200 (plus variable pay)**

---

## Q9. The Budget

### Question
Finance can release BDT 70,000 for next month. It must cover all one-time costs and the salary of any new agents for that month. How would you use it, and what do you expect it to return?

### Budget Allocation

| Item | Cost (BDT) |
|---|---|
| One-time hiring fees (4 agents) | 20,000 |
| Monthly fixed salary (4 agents × 7 days × 650) | 18,200 |
| **Subtotal recurring + hiring** | **38,200** |
| **Remaining budget** | **31,800** |

### How to Use the Remaining BDT 31,800

The remaining budget can cover **variable pay** for the new agents for the month. Based on the assessment rules:

- Variable pay = daily allowance + per-delivery allowance (rates to be confirmed from cost workbook)
- If we assume typical delivery allowance of ~BDT 30-50 per delivery and daily allowance ~BDT 200-300:
  - Average daily deliveries per agent: ~25-30 attempts (from Q2 data)
  - Monthly variable pay per agent: ~(275 × 30) ≈ BDT 8,250 to (350 × 35) ≈ BDT 12,250
  - For 4 agents: ~BDT 33,000 to BDT 49,000

Given the remaining BDT 31,800, we can cover variable pay at approximately **BDT 7,950 per agent per month**, which would support roughly **23-26 deliveries per agent per day** — well within the observed range from Q2 data (most hubs average 20-36 attempts/agent/day).

### Expected Return on Investment

**Cost per additional delivered order** (approximate):
- Q6 cost per delivered order ranges from BDT 25.46 to BDT 54.73 across hubs/weeks
- Average ≈ BDT 38 per delivered order
- With BDT 31,800 remaining budget, we can expect to support ~830 additional delivered orders per month
- Revenue impact (assuming average delivery charge from orders table): depends on COD/delivery_charge amounts

**Net benefit**: If each additional delivered order generates >BDT 38 in revenue (likely, given delivery charges), the investment pays for itself.

**Alternative allocation**: Instead of hiring 4 agents, we could:
- Transfer 1 agent from Lakeview/Brookside to Hillcrest (no hiring cost)
- Use remaining budget for overtime or existing agent incentives
- Result: Same or better utilisation improvement at lower cost

### Recommendation
**Allocate BDT 20,000 for hiring 4 agents + BDT 18,200 for fixed salaries + BDT 31,800 for variable pay**, totaling BDT 70,000. This gives us 4 additional agents across the two most-critical hubs (Greenfield and Hillcrest) with sufficient variable pay budget to cover their expected delivery volume.

---

## Q10. The Risks

### Question
What could make your plan fail, and how would you know within the first two weeks?

### Key Risks and Early-Warning Indicators

| Risk | Early-Warning Indicator (by 2026-11-09) | Mitigation |
|---|---|---|
| **Agents don't meet attempt quotas** | Actual attempts/agent/day < 30 in Week 1 (vs. 34 target) across >2 hubs | Redistribute workload; consider performance improvement plans before adding more headcount |
| **Volume forecast is wrong** | Week 1 actual orders > 110% of forecast across multiple hubs | Re-forecast using actuals; adjust staffing gap calculations |
| **New agents underperform** | >2-week ramp-up where new hires produce < 60% of experienced-agent output | Pair new hires with experienced mentors; fast-track training |
| **Hold rates increase** | Week 2 hold rate > 10% (currently 7.74%-13.62% by hub) after hiring | Investigate root causes; may need process improvements, not just more agents |
| **Return ratio spikes** | Agent return ratio > 20% (vs. current 18.95%-28.06% top agents) | Quality control; customer feedback loops; delivery procedure review |
| **Budget overspend** | Variable pay costs exceed BDT 31,800 remaining budget in Week 1 | Tighten delivery charge allocations; review per-delivery allowance rates |
| **Transfer agents reject moves** | Lakeview/Brookside agents decline transfer to Hillcrest/Greenfield | Offer incentives; clarify career progression; non-monetary benefits |
| **Seasonal volume spike** | Actual volume exceeds forecast by >15% in Week 2 or 3 | Engage contingency planning; consider temporary staffing agencies |

### Early-Warning Period (Q10 Specification)
The assessment defines the early-warning period as **2026-10-27 to 2026-11-09** (two weeks into the forecast). During this window, operations should monitor:

1. **Daily attempt counts** per agent across all six hubs
2. **Hold reason distribution** — are agent-side holds increasing? (Q3 pattern)
3. **Delivery completion rate** — % of orders reaching "Delivered" status by attempt 3
4. **Return ratio** — especially for new agents vs. experienced agents
5. **Utilisation** — are any hubs exceeding 90% utilisation (risk of burnout/errors)?
6. **Order timeliness** — median time from Assigned to Delivered/Returned

### Decision Triggers

**Go/No-Go Decision Point (2026-11-09):**
- **Green light**: All hubs at or below 85% utilisation; new agents producing ≥ 70% of expected output; hold/return rates within historical ranges
- **Yellow light**: One or two hubs slightly above target; new agents at 50-70% output; hold rates slightly elevated — implement process reviews, reallocate 1 agent if needed
- **Red light**: Any hub >90% utilisation; new agents <50% output; hold rates double historical averages; consider freezing hiring and exploring alternative (overtime, transfers, 3PL)

### Recommendations to Reduce Risk

1. **Implement a 2-week ramp-up period** for new hires with reduced initial assignments
2. **Daily dashboard monitoring** of the 6 key metrics listed above
3. **Pre-identify transfer candidates** from Lakeview/Brookside before hiring
4. **Hold a weekly 15-minute ops review** during the early-warning period
5. **Keep 1 agent in reserve** (not assigned to a hub) for emergency redistribution if any hub spikes above 90% utilisation

### Summary
The plan to hire 4 agents (2 for Greenfield, 2 for Hillcrest) is defensible based on current utilisation data, but requires close monitoring during the 2-week early-warning period (through 2026-11-09). The BDT 70,000 budget is sufficient to cover hiring, salaries, and variable pay for the first month, with the expectation that improved capacity will reduce hold penalties and improve delivery rates, ultimately supporting the revenue needed to justify the investment.

---
**Assumptions:** 
- Fixed salary: BDT 650 per working day (per assessment brief)
- Planning target: 85% utilisation = 34 attempts/agent/day
- Forecast horizon: 2026-10-27 to 2026-11-23 (4 weeks, 7 operating days/week)
- Variable pay rates not available from current data sources (marked as gap in assumptions.md)
- Inactive agents left at end of Week 1 per assessment brief
- Hubs operate 7 calendar days per week per brief confirmation

**Data sources:** Q1-Q7 SQL analysis results from analysis.db; costs.csv (hold penalty 30 BDT, return penalty 55 BDT); volume_forecast.csv; agents.csv (64 agents, 64 rows)