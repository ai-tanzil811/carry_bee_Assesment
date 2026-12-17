-- Q7: Four-Week Staffing Forecast
-- Calculate required agents and the staffing gap for each of the four forecast weeks.
-- Forecast horizon: 2026-10-27 to 2026-11-23, four weeks.
-- Q10 early-warning period: 2026-10-27 to 2026-11-09
--
-- Rules from brief:
-- - Standard capacity: 40 attempts per agent per day
-- - Planning target: 85% utilisation = 34 attempts per agent per day
-- - Hubs operate every calendar day, so each forecast week has 7 operating days
-- - For staffing, count every active agent as available every day
-- - Forecast required attempts using empirically measured attempts-per-order factor from historical data
-- - Do not assume one order equals one attempt
-- - Calculate staffing from planning target: CEILING(required_attempts / (34 * operating_days))
-- - Operating days per week = 7 (confirmed in brief: "Hubs operate every calendar day")
--
-- Step 1: Measure attempts-per-order factor from historical data (Week 1 & 2)
-- Step 2: Apply to forecast expected orders
-- Step 3: Calculate required agents at planning target
-- Step 4: Compare with current active agent count to find gap

WITH historical_attempts AS (
    -- Measure attempts per order from Week 1 & 2 data
    SELECT
        COUNT(DISTINCT order_id) AS unique_orders,
        COUNT(*) AS total_assigned_attempts
    FROM assessment_raw.order_logs
    WHERE status = 'Assigned'
      AND DATE(event_time) BETWEEN '2026-10-13' AND '2026-10-26'
),
attempts_per_order AS (
    SELECT
        CASE WHEN unique_orders > 0 THEN total_assigned_attempts::numeric / unique_orders ELSE 3.0 END AS avg_attempts_per_order
    FROM historical_attempts
),
forecast_weekly AS (
    SELECT
        hub_id,
        week_start,
        week_end,
        expected_orders,
        -- Calculate required attempts using empirically measured factor
        expected_orders * (SELECT avg_attempts_per_order FROM attempts_per_order) AS required_attempts
    FROM assessment_raw.volume_forecast
),
required_agents AS (
    SELECT
        f.hub_id,
        f.week_start,
        f.week_end,
        f.expected_orders,
        f.required_attempts,
        -- Operating days: 7 per week (confirmed: "Hubs operate every calendar day")
        7 AS operating_days,
        -- Required agents at planning target (34 attempts per agent per day)
        CEILING(f.required_attempts / (34 * 7)) AS required_agent_count,
        -- Current active agents per hub
        (SELECT COUNT(*) FROM assessment_raw.agents WHERE hub_id = f.hub_id AND active_status = 'Active') AS current_active_agents,
        -- Staffing gap
        CEILING(f.required_attempts / (34 * 7)) - (SELECT COUNT(*) FROM assessment_raw.agents WHERE hub_id = f.hub_id AND active_status = 'Active') AS staffing_gap
    FROM forecast_weekly f
)
SELECT
    hub_id,
    week_start,
    week_end,
    expected_orders,
    ROUND(required_attempts, 2) AS required_attempts,
    operating_days,
    required_agent_count,
    current_active_agents,
    staffing_gap
FROM required_agents
ORDER BY hub_id, week_start;
