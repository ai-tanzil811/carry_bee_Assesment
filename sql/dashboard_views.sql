-- Public dashboard contract.
-- These views expose only hub/day/week aggregates; raw order and agent records
-- remain private in assessment_raw. Review the projected columns before changing.
CREATE OR REPLACE VIEW public.dashboard_data_status
WITH (security_invoker = false, security_barrier = true)
AS
SELECT
    EXISTS (SELECT 1 FROM assessment_raw.hubs) AS has_hubs,
    EXISTS (SELECT 1 FROM assessment_raw.orders) AS has_orders,
    EXISTS (SELECT 1 FROM assessment_raw.order_logs) AS has_order_events,
    EXISTS (SELECT 1 FROM assessment_raw.volume_forecast) AS has_forecast,
    (
        EXISTS (SELECT 1 FROM assessment_raw.hubs)
        AND EXISTS (SELECT 1 FROM assessment_raw.orders)
        AND EXISTS (SELECT 1 FROM assessment_raw.order_logs)
        AND EXISTS (SELECT 1 FROM assessment_raw.volume_forecast)
    ) AS is_loaded;

CREATE OR REPLACE VIEW public.dashboard_hub_weekly
WITH (security_invoker = false, security_barrier = true)
AS
WITH week_periods (week_label, week_start, week_end) AS (
    VALUES
        ('Week 1'::text, DATE '2026-10-13', DATE '2026-10-19'),
        ('Week 2'::text, DATE '2026-10-20', DATE '2026-10-26')
),
available_agents AS (
    SELECT
        h.hub_id,
        w.week_label,
        w.week_start,
        w.week_end,
        COUNT(a.agent_id) FILTER (
            WHERE a.agent_id IS NOT NULL
              AND (w.week_label = 'Week 1' OR a.active_status = 'Active')
        )::integer AS agent_count
    FROM assessment_raw.hubs AS h
    CROSS JOIN week_periods AS w
    LEFT JOIN assessment_raw.agents AS a
        ON a.hub_id = h.hub_id
       AND a.joining_date <= w.week_end
    GROUP BY h.hub_id, w.week_label, w.week_start, w.week_end
),
event_totals AS (
    SELECT
        a.hub_id,
        w.week_label,
        COUNT(*) FILTER (WHERE l.status = 'Assigned')::integer AS attempts,
        COUNT(*) FILTER (WHERE l.status = 'Delivered')::integer AS delivered_events,
        COUNT(*) FILTER (WHERE l.status = 'Hold')::integer AS hold_events,
        COUNT(*) FILTER (WHERE l.status = 'Returned')::integer AS returned_events
    FROM assessment_raw.order_logs AS l
    JOIN assessment_raw.agents AS a ON a.agent_id = l.agent_id
    JOIN week_periods AS w
        ON l.event_time >= w.week_start
       AND l.event_time < w.week_end + 1
    GROUP BY a.hub_id, w.week_label
)
SELECT
    h.hub_id,
    h.hub_name,
    h.cluster,
    w.week_label,
    w.week_start,
    w.week_end,
    aa.agent_count AS available_agents,
    COALESCE(et.attempts, 0) AS attempts,
    aa.agent_count * 7 * 40 AS capacity_attempts,
    ROUND(
        COALESCE(et.attempts, 0)::numeric
        / NULLIF(aa.agent_count * 7 * 40, 0) * 100,
        2
    ) AS utilisation_pct,
    COALESCE(et.delivered_events, 0) AS delivered_events,
    COALESCE(et.hold_events, 0) AS hold_events,
    COALESCE(et.returned_events, 0) AS returned_events
FROM assessment_raw.hubs AS h
CROSS JOIN week_periods AS w
JOIN available_agents AS aa
    ON aa.hub_id = h.hub_id
   AND aa.week_label = w.week_label
LEFT JOIN event_totals AS et
    ON et.hub_id = h.hub_id
   AND et.week_label = w.week_label;

CREATE OR REPLACE VIEW public.dashboard_daily_hub_productivity
WITH (security_invoker = false, security_barrier = true)
AS
WITH calendar_days AS (
    SELECT day_value::date AS work_date
    FROM generate_series(
        TIMESTAMP '2026-10-13 00:00:00',
        TIMESTAMP '2026-10-26 00:00:00',
        INTERVAL '1 day'
    ) AS day_value
),
daily_agents AS (
    SELECT
        h.hub_id,
        d.work_date,
        COUNT(a.agent_id)::integer AS available_agents
    FROM assessment_raw.hubs AS h
    CROSS JOIN calendar_days AS d
    LEFT JOIN assessment_raw.agents AS a
        ON a.hub_id = h.hub_id
       AND a.joining_date <= d.work_date
       AND (
            d.work_date <= DATE '2026-10-19'
            OR a.active_status = 'Active'
       )
    GROUP BY h.hub_id, d.work_date
),
daily_events AS (
    SELECT
        a.hub_id,
        l.event_time::date AS work_date,
        COUNT(*) FILTER (WHERE l.status = 'Assigned')::integer AS attempts,
        COUNT(*) FILTER (WHERE l.status = 'Delivered')::integer AS delivered_events,
        COUNT(*) FILTER (WHERE l.status = 'Hold')::integer AS hold_events,
        COUNT(*) FILTER (WHERE l.status = 'Returned')::integer AS returned_events
    FROM assessment_raw.order_logs AS l
    JOIN assessment_raw.agents AS a ON a.agent_id = l.agent_id
    WHERE l.event_time >= TIMESTAMP '2026-10-13 00:00:00'
      AND l.event_time < TIMESTAMP '2026-10-27 00:00:00'
    GROUP BY a.hub_id, l.event_time::date
)
SELECT
    h.hub_id,
    h.hub_name,
    h.cluster,
    d.work_date,
    da.available_agents,
    COALESCE(de.attempts, 0) AS attempts,
    COALESCE(de.delivered_events, 0) AS delivered_events,
    COALESCE(de.hold_events, 0) AS hold_events,
    COALESCE(de.returned_events, 0) AS returned_events
FROM assessment_raw.hubs AS h
CROSS JOIN calendar_days AS d
JOIN daily_agents AS da
    ON da.hub_id = h.hub_id
   AND da.work_date = d.work_date
LEFT JOIN daily_events AS de
    ON de.hub_id = h.hub_id
   AND de.work_date = d.work_date;

CREATE OR REPLACE VIEW public.dashboard_week2_hold_reasons
WITH (security_invoker = false, security_barrier = true)
AS
WITH reason_counts AS (
    SELECT
        a.hub_id,
        l.hold_reason,
        COUNT(*)::integer AS reason_count,
        COUNT(*) FILTER (
            WHERE l.hold_reason IN (
                'Late Dispatch',
                'Not Attempted',
                'Agent Time Shortage'
            )
        )::integer AS agent_side_count
    FROM assessment_raw.order_logs AS l
    JOIN assessment_raw.agents AS a ON a.agent_id = l.agent_id
    WHERE l.event_time >= TIMESTAMP '2026-10-20 00:00:00'
      AND l.event_time < TIMESTAMP '2026-10-27 00:00:00'
      AND l.status = 'Hold'
    GROUP BY a.hub_id, l.hold_reason
),
ranked_reasons AS (
    SELECT
        hub_id,
        hold_reason,
        reason_count,
        SUM(reason_count) OVER (PARTITION BY hub_id)::integer AS total_holds,
        SUM(agent_side_count) OVER (PARTITION BY hub_id)::integer AS agent_side_holds,
        ROW_NUMBER() OVER (
            PARTITION BY hub_id
            ORDER BY reason_count DESC, hold_reason
        ) AS reason_rank
    FROM reason_counts
)
SELECT
    h.hub_id,
    h.hub_name,
    h.cluster,
    rr.hold_reason,
    rr.reason_count,
    rr.total_holds,
    rr.agent_side_holds,
    ROUND(
        rr.agent_side_holds::numeric / NULLIF(rr.total_holds, 0) * 100,
        2
    ) AS agent_side_share_pct,
    rr.reason_rank
FROM ranked_reasons AS rr
JOIN assessment_raw.hubs AS h ON h.hub_id = rr.hub_id;

CREATE OR REPLACE VIEW public.dashboard_held_order_outcomes
WITH (security_invoker = false, security_barrier = true)
AS
WITH held_orders AS (
    SELECT DISTINCT l.order_id
    FROM assessment_raw.order_logs AS l
    WHERE l.status = 'Hold'
      AND l.event_time >= TIMESTAMP '2026-10-13 00:00:00'
      AND l.event_time < TIMESTAMP '2026-10-27 00:00:00'
),
latest_event AS (
    SELECT
        l.order_id,
        l.status,
        ROW_NUMBER() OVER (
            PARTITION BY l.order_id
            ORDER BY l.event_time DESC, l.log_id DESC
        ) AS event_rank
    FROM assessment_raw.order_logs AS l
    JOIN held_orders AS ho ON ho.order_id = l.order_id
),
outcomes AS (
    SELECT
        o.hub_id,
        COUNT(*)::integer AS held_orders,
        COUNT(*) FILTER (WHERE le.status = 'Delivered')::integer AS finally_delivered,
        COUNT(*) FILTER (WHERE le.status = 'Returned')::integer AS finally_returned,
        COUNT(*) FILTER (WHERE le.status = 'Hold')::integer AS still_on_hold
    FROM latest_event AS le
    JOIN assessment_raw.orders AS o ON o.order_id = le.order_id
    WHERE le.event_rank = 1
    GROUP BY o.hub_id
)
SELECT
    h.hub_id,
    h.hub_name,
    h.cluster,
    COALESCE(o.held_orders, 0) AS held_orders,
    COALESCE(o.finally_delivered, 0) AS finally_delivered,
    COALESCE(o.finally_returned, 0) AS finally_returned,
    COALESCE(o.still_on_hold, 0) AS still_on_hold,
    ROUND(
        o.finally_delivered::numeric / NULLIF(o.held_orders, 0) * 100,
        2
    ) AS delivered_share_pct,
    ROUND(
        o.finally_returned::numeric / NULLIF(o.held_orders, 0) * 100,
        2
    ) AS returned_share_pct,
    ROUND(
        o.still_on_hold::numeric / NULLIF(o.held_orders, 0) * 100,
        2
    ) AS still_on_hold_share_pct
FROM assessment_raw.hubs AS h
LEFT JOIN outcomes AS o ON o.hub_id = h.hub_id;

CREATE OR REPLACE VIEW public.dashboard_forecast_staffing
WITH (security_invoker = false, security_barrier = true)
AS
WITH historical_volume AS (
    SELECT COUNT(*)::numeric AS orders
    FROM assessment_raw.orders AS o
    WHERE o.created_at >= TIMESTAMP '2026-10-13 00:00:00'
      AND o.created_at < TIMESTAMP '2026-10-27 00:00:00'
),
historical_attempts AS (
    SELECT COUNT(*)::numeric AS attempts
    FROM assessment_raw.order_logs AS l
    WHERE l.status = 'Assigned'
      AND l.event_time >= TIMESTAMP '2026-10-13 00:00:00'
      AND l.event_time < TIMESTAMP '2026-10-27 00:00:00'
),
attempt_factor AS (
    SELECT ha.attempts / NULLIF(hv.orders, 0) AS attempts_per_order
    FROM historical_attempts AS ha
    CROSS JOIN historical_volume AS hv
)
SELECT
    h.hub_id,
    h.hub_name,
    h.cluster,
    f.week_start,
    f.week_end,
    f.expected_orders,
    af.attempts_per_order,
    f.expected_orders * af.attempts_per_order AS required_attempts,
    CEILING(f.expected_orders * af.attempts_per_order / (34 * 7))::integer
        AS required_agents,
    (
        SELECT COUNT(*)::integer
        FROM assessment_raw.agents AS a
        WHERE a.hub_id = f.hub_id
          AND a.active_status = 'Active'
          AND a.joining_date <= f.week_start
    ) AS active_agents,
    CEILING(f.expected_orders * af.attempts_per_order / (34 * 7))::integer
        - (
            SELECT COUNT(*)::integer
            FROM assessment_raw.agents AS a
            WHERE a.hub_id = f.hub_id
              AND a.active_status = 'Active'
              AND a.joining_date <= f.week_start
        ) AS staffing_gap
FROM assessment_raw.volume_forecast AS f
JOIN assessment_raw.hubs AS h ON h.hub_id = f.hub_id
CROSS JOIN attempt_factor AS af;

GRANT USAGE ON SCHEMA public TO anon;
REVOKE ALL ON public.dashboard_data_status FROM PUBLIC, anon, authenticated;
REVOKE ALL ON public.dashboard_hub_weekly FROM PUBLIC, anon, authenticated;
REVOKE ALL ON public.dashboard_daily_hub_productivity FROM PUBLIC, anon, authenticated;
REVOKE ALL ON public.dashboard_week2_hold_reasons FROM PUBLIC, anon, authenticated;
REVOKE ALL ON public.dashboard_held_order_outcomes FROM PUBLIC, anon, authenticated;
REVOKE ALL ON public.dashboard_forecast_staffing FROM PUBLIC, anon, authenticated;
GRANT SELECT ON
    public.dashboard_data_status,
    public.dashboard_hub_weekly,
    public.dashboard_daily_hub_productivity,
    public.dashboard_week2_hold_reasons,
    public.dashboard_held_order_outcomes,
    public.dashboard_forecast_staffing
TO anon;
