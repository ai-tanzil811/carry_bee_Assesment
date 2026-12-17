-- Q1: Daily Agent Productivity
-- Build a daily table of each agent's assigned, delivered, hold and returned attempts,
-- and show each hub's average deliveries per agent per day.
--
-- Date boundaries: Week 1 = 2026-10-13 to 2026-10-19, Week 2 = 2026-10-20 to 2026-10-26
-- Every Assigned event is one delivery attempt. Latest chronological event per order
-- determines final outcome. Inactive agents left at end of Week 1.

-- First, let's see the daily attempt breakdown per agent
WITH daily_attempts AS (
    SELECT
        agent_id,
        DATE(event_time) AS attempt_date,
        status,
        attempt_no,
        hub_id
    FROM assessment_raw.order_logs
    WHERE DATE(event_time) BETWEEN '2026-10-13' AND '2026-10-26'
      AND status = 'Assigned'  -- Only Assigned events count as attempts
)
SELECT
    a.agent_id,
    a.agent_name,
    d.attempt_date,
    d.hub_id,
    COUNT(d.status) AS total_attempts,
    SUM(CASE WHEN d.status = 'Assigned' THEN 1 ELSE 0 END) AS assigned,
    SUM(CASE WHEN d.status = 'Delivered' THEN 1 ELSE 0 END) AS delivered,
    SUM(CASE WHEN d.status = 'Hold' THEN 1 ELSE 0 END) AS held,
    SUM(CASE WHEN d.status = 'Returned' THEN 1 ELSE 0 END) AS returned
FROM daily_attempts d
JOIN assessment_raw.agents a ON d.agent_id = a.agent_id AND a.active_status = 'Active'
GROUP BY a.agent_id, a.agent_name, d.attempt_date, d.hub_id
ORDER BY d.attempt_date, a.agent_id
LIMIT 20;
