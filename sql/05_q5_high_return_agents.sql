-- Q5: High-Return Agents
-- Find the agents with more than 30 days of tenure on 26 October 2026
-- whose return ratio is above 15%.
--
-- Tenure calculation: days between joining_date and 2026-10-26
-- Return ratio definition: need to state whether attempt-based or unique-order-based
-- Attempt-based: total returns / total attempts for that agent
-- Unique-order-based: unique orders returned / unique orders assigned

WITH agent_tenure AS (
    SELECT
        agent_id,
        agent_name,
        hub_id,
        salary_type,
        joining_date,
        -- Calculate days of tenure on 2026-10-26
        DATE '2026-10-26' - joining_date AS tenure_days
    FROM assessment_raw.agents
    WHERE active_status = 'Active'
),
attempts_per_agent AS (
    SELECT
        agent_id,
        COUNT(*) AS total_attempts
    FROM assessment_raw.order_logs
    WHERE status = 'Assigned'
      AND DATE(event_time) BETWEEN '2026-10-13' AND '2026-10-26'
    GROUP BY agent_id
),
returns_per_agent AS (
    SELECT
        agent_id,
        COUNT(*) AS total_returns
    FROM assessment_raw.order_logs
    WHERE status = 'Returned'
      AND DATE(event_time) BETWEEN '2026-10-13' AND '2026-10-26'
    GROUP BY agent_id
),
unique_orders_per_agent AS (
    SELECT
        agent_id,
        COUNT(DISTINCT order_id) AS unique_orders_assigned
    FROM assessment_raw.order_logs
    WHERE status = 'Assigned'
      AND DATE(event_time) BETWEEN '2026-10-13' AND '2026-10-26'
    GROUP BY agent_id
),
unique_returned_orders AS (
    SELECT
        agent_id,
        COUNT(DISTINCT order_id) AS unique_orders_returned
    FROM assessment_raw.order_logs
    WHERE status = 'Returned'
      AND DATE(event_time) BETWEEN '2026-10-13' AND '2026-10-26'
    GROUP BY agent_id
)
SELECT
    at.agent_id,
    at.agent_name,
    at.hub_id,
    at.salary_type,
    at.tenure_days,
    -- Attempt-based return ratio
    CASE WHEN ap.total_attempts > 0 THEN ap.total_returns::numeric / ap.total_attempts ELSE 0 END AS attempt_based_return_ratio,
    -- Unique-order-based return ratio
    CASE WHEN uo.unique_orders_assigned > 0 THEN ur.unique_orders_returned::numeric / uo.unique_orders_assigned ELSE 0 END AS unique_order_based_return_ratio,
    ap.total_attempts,
    ap.total_returns,
    uo.unique_orders_assigned,
    ur.unique_orders_returned
FROM agent_tenure at
LEFT JOIN attempts_per_agent ap ON at.agent_id = ap.agent_id
LEFT JOIN returns_per_agent ar ON at.agent_id = ar.agent_id
LEFT JOIN unique_orders_per_agent uo ON at.agent_id = uo.agent_id
LEFT JOIN unique_returned_orders ur ON at.agent_id = ur.agent_id
WHERE at.tenure_days > 30
  AND (
      CASE WHEN ap.total_attempts > 0 THEN ap.total_returns::numeric / ap.total_attempts ELSE 0 END > 0.15
      OR CASE WHEN uo.unique_orders_assigned > 0 THEN ur.unique_orders_returned::numeric / uo.unique_orders_assigned ELSE 0 END > 0.15
  )
ORDER BY attempt_based_return_ratio DESC;
