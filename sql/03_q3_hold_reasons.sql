-- Q3: Hold Reasons
-- For Week 2, find each hub's total holds, the share that are agent-side,
-- and its top two hold reasons.
--
-- Agent-side hold reasons: Agent Time Shortage
-- All other hold reasons are customer-side
-- Week 2: 2026-10-20 to 2026-10-26

WEEK2 AS (
    SELECT *
    FROM assessment_raw.order_logs
    WHERE DATE(event_time) BETWEEN '2026-10-20' AND '2026-10-26'
),
holds AS (
    SELECT
        hub_id,
        hold_reason,
        COUNT(*) AS total_holds,
        -- Determine if agent-side: only "Agent Time Shortage" is agent-side
        CASE WHEN hold_reason = 'Agent Time Shortage' THEN 1 ELSE 0 END AS is_agent_side
    FROM WEEK2
    WHERE status = 'Hold'
    GROUP BY hub_id, hold_reason, is_agent_side
),
hub_totals AS (
    SELECT
        hub_id,
        COUNT(*) AS total_holds_week2,
        SUM(CASE WHEN hold_reason = 'Agent Time Shortage' THEN 1 ELSE 0 END) AS agent_side_holds,
        -- Calculate agent-side share
        CASE WHEN COUNT(*) > 0 THEN SUM(CASE WHEN hold_reason = 'Agent Time Shortage' THEN 1 ELSE 0 END) / COUNT(*)::numeric ELSE 0 END AS agent_side_share
    FROM WEEK2
    WHERE status = 'Hold'
    GROUP BY hub_id
),
reason_ranks AS (
    SELECT
        hub_id,
        hold_reason,
        COUNT(*) AS reason_count,
        ROW_NUMBER() OVER (PARTITION BY hub_id ORDER BY COUNT(*) DESC) AS rn
    FROM WEEK2
    WHERE status = 'Hold'
    GROUP BY hub_id, hold_reason
)
SELECT
    ht.hub_id,
    h.hub_name,
    ht.total_holds_week2,
    ht.agent_side_holds,
    ROUND(ht.agent_side_share * 100, 2) AS agent_side_pct,
    r1.hold_reason AS top_reason_1,
    r1.reason_count AS top_1_count,
    r2.hold_reason AS top_reason_2,
    r2.reason_count AS top_2_count
FROM hub_totals ht
JOIN assessment_raw.hubs h ON ht.hub_id = h.hub_id
LEFT JOIN reason_ranks r1 ON ht.hub_id = r1.hub_id AND r1.rn = 1
LEFT JOIN reason_ranks r2 ON ht.hub_id = r2.hub_id AND r2.rn = 2
ORDER BY ht.hub_id;
