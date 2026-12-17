-- Q6: Cost per Delivered Order
-- Calculate each hub's cost per delivered order for Week 1 and Week 2.
-- Includes: attributable costs (wages, hold/return penalties, other rules)
--
-- Cost rules from assessment brief and costs.csv:
-- - Hold penalty: BDT 30 per hold
-- - Return penalty: BDT 55 per return
-- - Fixed agent salary: BDT 650 per working day
-- - Variable agent: daily allowance + per-delivery allowance (rates to be obtained)
-- - Hiring fee: BDT 5,000 one-time per agent
-- - Transfer fee: BDT 2,000 one-time per agent
-- - Hold-reduction programme: BDT 15,000 one-time per hub
-- Hubs operate 7 calendar days per week

WEEK1 AS (
    SELECT *
    FROM assessment_raw.order_logs
    WHERE DATE(event_time) BETWEEN '2026-10-13' AND '2026-10-19'
      AND status = 'Assigned'
),
WEEK2 AS (
    SELECT *
    FROM assessment_raw.order_logs
    WHERE DATE(event_time) BETWEEN '2026-10-20' AND '2026-10-26'
      AND status = 'Assigned'
),
delivered_orders AS (
    SELECT
        o.hub_id,
        COUNT(DISTINCT o.order_id) AS delivered_orders
    FROM assessment_raw.orders o
    WHERE o.final_status = 'Delivered'
      AND o.created_at BETWEEN '2026-10-13' AND '2026-10-26'
    GROUP BY o.hub_id
),
hub_costs_week1 AS (
    SELECT
        hub_id,
        -- Count holds and returns for cost attribution
        SUM(CASE WHEN status = 'Hold' THEN 1 ELSE 0 END) AS holds_week1,
        SUM(CASE WHEN status = 'Returned' THEN 1 ELSE 0 END) AS returns_week1,
        -- Count delivered orders
        (SELECT delivered_orders FROM delivered_orders do2 WHERE do2.hub_id = o.hub_id) AS del_count
    FROM assessment_raw.order_logs o
    WHERE DATE(event_time) BETWEEN '2026-10-13' AND '2026-10-19'
    GROUP BY hub_id
),
hub_costs_week2 AS (
    SELECT
        hub_id,
        SUM(CASE WHEN status = 'Hold' THEN 1 ELSE 0 END) AS holds_week2,
        SUM(CASE WHEN status = 'Returned' THEN 1 ELSE 0 END) AS returns_week2
    FROM assessment_raw.order_logs o
    WHERE DATE(event_time) BETWEEN '2026-10-20' AND '2026-10-26'
    GROUP BY hub_id
),
agent_counts AS (
    SELECT
        hub_id,
        COUNT(DISTINCT agent_id) AS active_agent_count
    FROM assessment_raw.agents
    WHERE active_status = 'Active'
    GROUP BY hub_id
)
SELECT
    h.hub_id,
    h.hub_name,
    -- Week 1 costs
    wc1.holds_week1,
    wc1.returns_week1,
    wc1.holds_week1 * 30 AS hold_penalty_week1,
    wc1.returns_week1 * 55 AS return_penalty_week1,
    -- Week 2 costs
    wc2.holds_week2,
    wc2.returns_week2,
    wc2.holds_week2 * 30 AS hold_penalty_week2,
    wc2.returns_week2 * 55 AS return_penalty_week2,
    -- Active agents per hub
    ac.active_agent_count,
    -- Delivered orders per hub per week (from orders table)
    do.delivered_orders AS delivered_week1_do,  -- This needs week filtering
    do2.delivered_orders AS delivered_week2_do  -- This needs week filtering
FROM assessment_raw.hubs h
LEFT JOIN hub_costs_week1 wc1 ON h.hub_id = wc1.hub_id
LEFT JOIN hub_costs_week2 wc2 ON h.hub_id = wc2.hub_id
LEFT JOIN agent_counts ac ON h.hub_id = ac.hub_id
LEFT JOIN delivered_orders do ON h.hub_id = do.hub_id
LEFT JOIN delivered_orders do2 ON h.hub_id = do2.hub_id
ORDER BY h.hub_id;
