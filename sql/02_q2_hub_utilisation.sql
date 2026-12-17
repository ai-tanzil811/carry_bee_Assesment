-- Q2: Hub Utilisation in Week 1 and Week 2
-- Compare each hub's attempts and utilisation in Week 1 and Week 2,
-- and flag the hubs above target in Week 2.
--
-- Definition of utilisation: attempts / available agent-days
-- Standard capacity: 40 attempts per agent per day
-- Planning target: 85% of standard = 34 attempts per agent per day
-- Hubs operate every calendar day (7 days/week)
-- Inactive agents left at end of Week 1

WITH weekly_attempts AS (
    SELECT
        hub_id,
        CASE WHEN DATE(event_time) BETWEEN '2026-10-13' AND '2026-10-19' THEN 'Week 1'
             WHEN DATE(event_time) BETWEEN '2026-10-20' AND '2026-10-26' THEN 'Week 2' END AS week_label,
         COUNT(*) AS total_attempts
    FROM assessment_raw.order_logs
    WHERE DATE(event_time) BETWEEN '2026-10-13' AND '2026-10-26'
      AND status = 'Assigned'
    GROUP BY hub_id,
             CASE WHEN DATE(event_time) BETWEEN '2026-10-13' AND '2026-10-19' THEN 'Week 1'
                  WHEN DATE(event_time) BETWEEN '2026-10-20' AND '2026-10-26' THEN 'Week 2' END
),
active_agents_per_hub AS (
    SELECT
        hub_id,
        COUNT(DISTINCT agent_id) AS active_agent_count
    FROM assessment_raw.agents
    WHERE active_status = 'Active'
    GROUP BY hub_id
),
weekly_utilisation AS (
    SELECT
        wa.hub_id,
        h.hub_name,
        wa.week_label,
        wa.total_attempts,
        aa.active_agent_count,
        -- Utilisation: attempts per active agent across the week (7 days)
        -- per-agent daily average = total_attempts / (active_agent_count * 7)
        wa.total_attempts / NULLIF(aa.active_agent_count * 7, 0) AS daily_attempts_per_agent,
        -- Flag if above planning target (34 attempts per agent per day)
        CASE WHEN wa.total_attempts / NULLIF(aa.active_agent_count * 7, 0) > 34 THEN 'YES' ELSE 'NO' END AS above_target
    FROM weekly_attempts wa
    JOIN assessment_raw.hubs h ON wa.hub_id = h.hub_id
    JOIN active_agents_per_hub aa ON wa.hub_id = aa.hub_id
)
SELECT
    hub_id,
    hub_name,
    week_label,
    total_attempts,
    active_agent_count,
    ROUND(daily_attempts_per_agent, 2) AS daily_attempts_per_agent,
    above_target
FROM weekly_utilisation
ORDER BY hub_id, week_label;
