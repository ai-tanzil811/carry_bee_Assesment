-- Q4: What Happens to Held Orders
-- For orders held at least once, find the share that were finally delivered,
-- returned or are still on hold, by hub.
--
-- Key rule: For final order outcomes, select the latest chronological event per order;
-- do not count every historical Hold as a final outcome.
-- Week 1 & 2 combined: 2026-10-13 to 2026-10-26

WITH held_orders AS (
    SELECT DISTINCT order_id
    FROM assessment_raw.order_logs
    WHERE status = 'Hold'
      AND DATE(event_time) BETWEEN '2026-10-13' AND '2026-10-26'
),
latest_event_per_order AS (
    SELECT
        order_id,
        status,
        hold_reason,
        event_time,
        attempt_no,
        ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY event_time DESC) AS rn
    FROM assessment_raw.order_logs
    WHERE order_id IN (SELECT order_id FROM held_orders)
),
final_outcomes AS (
    SELECT
        order_id,
        status,
        hold_reason
    FROM latest_event_per_order
    WHERE rn = 1  -- Latest event per order
),
delivered_returned_hold AS (
    SELECT
        o.hub_id,
        fo.status,
        COUNT(*) AS order_count
    FROM final_outcomes fo
    JOIN assessment_raw.orders o ON fo.order_id = o.order_id
    GROUP BY o.hub_id, fo.status
)
SELECT
    h.hub_id,
    h.hub_name,
    SUM(CASE WHEN dorh.status = 'Delivered' THEN dorh.order_count ELSE 0 END) AS finally_delivered,
    SUM(CASE WHEN dorh.status = 'Returned' THEN dorh.order_count ELSE 0 END) AS finally_returned,
    SUM(CASE WHEN dorh.status = 'Hold' THEN dorh.order_count ELSE 0 END) AS still_on_hold,
    -- Calculate percentages based on total held orders per hub
    COUNT(DISTINCT CASE WHEN fo.status = 'Hold' THEN fo.order_id ELSE NULL END) OVER (PARTITION BY h.hub_id) AS total_held_orders,
    ROUND(100.0 * SUM(CASE WHEN dorh.status = 'Delivered' THEN dorh.order_count ELSE 0 END) / NULLIF(COUNT(DISTINCT CASE WHEN fo.status = 'Hold' THEN fo.order_id ELSE NULL END) OVER (PARTITION BY h.hub_id), 0), 2) AS delivered_pct,
    ROUND(100.0 * SUM(CASE WHEN dorh.status = 'Returned' THEN dorh.order_count ELSE 0 END) / NULLIF(COUNT(DISTINCT CASE WHEN fo.status = 'Hold' THEN fo.order_id ELSE NULL END) OVER (PARTITION BY h.hub_id), 0), 2) AS returned_pct,
    ROUND(100.0 * SUM(CASE WHEN dorh.status = 'Hold' THEN dorh.order_count ELSE 0 END) / NULLIF(COUNT(DISTINCT CASE WHEN fo.status = 'Hold' THEN fo.order_id ELSE NULL END) OVER (PARTITION BY h.hub_id), 0), 2) AS still_hold_pct
FROM delivered_returned_hold dorh
JOIN assessment_raw.hubs h ON dorh.hub_id = h.hub_id
JOIN assessment_raw.orders o ON dorh.order_id = o.order_id
GROUP BY h.hub_id, h.hub_name
ORDER BY h.hub_id;
