import sqlite3
import csv
from pathlib import Path

def run_query_to_csv(conn, query, output_path):
    cur = conn.cursor()
    cur.execute(query)
    columns = [description[0] for description in cur.description]
    rows = cur.fetchall()

    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)
    return columns, rows

db_path = Path("analysis.db")
conn = sqlite3.connect(db_path)

out_dir = Path("deliverables/sql_results")
out_dir.mkdir(parents=True, exist_ok=True)

# Q1: Daily agent productivity sample
q1_sql = """
WITH daily_attempts AS (
    SELECT
        l.agent_id,
        date(l.event_time) AS attempt_date,
        l.status,
        a.hub_id
    FROM assessment_raw_order_logs l
    JOIN assessment_raw_agents a ON l.agent_id = a.agent_id
    WHERE date(l.event_time) BETWEEN '2026-10-13' AND '2026-10-26'
      AND l.status = 'Assigned'
)
SELECT
    a.agent_id,
    a.agent_name,
    d.attempt_date,
    d.hub_id,
    count(*) AS assigned_attempts,
    (SELECT count(*) FROM assessment_raw_order_logs l2
     WHERE l2.agent_id = a.agent_id AND date(l2.event_time) = d.attempt_date AND l2.status = 'Delivered') AS delivered,
    (SELECT count(*) FROM assessment_raw_order_logs l2
     WHERE l2.agent_id = a.agent_id AND date(l2.event_time) = d.attempt_date AND l2.status = 'Hold') AS held,
    (SELECT count(*) FROM assessment_raw_order_logs l2
     WHERE l2.agent_id = a.agent_id AND date(l2.event_time) = d.attempt_date AND l2.status = 'Returned') AS returned
FROM daily_attempts d
JOIN assessment_raw_agents a ON d.agent_id = a.agent_id AND a.active_status = 'Active'
GROUP BY a.agent_id, a.agent_name, d.attempt_date, d.hub_id
ORDER BY d.attempt_date, a.agent_id
LIMIT 20;
"""
run_query_to_csv(conn, q1_sql, out_dir / "q1_daily_productivity_sample.csv")

# Q1 Hub summary
q1_hub_sql = """
WITH agent_daily_deliv AS (
    SELECT
        a.hub_id,
        l.agent_id,
        date(l.event_time) AS work_date,
        sum(CASE WHEN l.status = 'Delivered' THEN 1 ELSE 0 END) as delivered_count
    FROM assessment_raw_order_logs l
    JOIN assessment_raw_agents a ON l.agent_id = a.agent_id
    WHERE date(l.event_time) BETWEEN '2026-10-13' AND '2026-10-26'
    GROUP BY a.hub_id, l.agent_id, date(l.event_time)
)
SELECT
    h.hub_id,
    h.hub_name,
    round(avg(ad.delivered_count), 2) AS avg_deliveries_per_agent_per_day
FROM agent_daily_deliv ad
JOIN assessment_raw_hubs h ON ad.hub_id = h.hub_id
GROUP BY h.hub_id, h.hub_name
ORDER BY h.hub_id;
"""
cols, rows = run_query_to_csv(conn, q1_hub_sql, out_dir / "q1_hub_summary.csv")
print("=== Q1 Hub Summary ===")
print(cols)
for row in rows: print(row)

# Q2: Hub Utilisation
q2_sql = """
WITH weekly_attempts AS (
    SELECT
        a.hub_id,
        CASE WHEN date(l.event_time) BETWEEN '2026-10-13' AND '2026-10-19' THEN 'Week 1'
             WHEN date(l.event_time) BETWEEN '2026-10-20' AND '2026-10-26' THEN 'Week 2' END AS week_label,
        count(*) AS total_attempts
    FROM assessment_raw_order_logs l
    JOIN assessment_raw_agents a ON l.agent_id = a.agent_id
    WHERE date(l.event_time) BETWEEN '2026-10-13' AND '2026-10-26'
      AND l.status = 'Assigned'
    GROUP BY a.hub_id, week_label
),
active_agents AS (
    SELECT hub_id, count(*) as active_count
    FROM assessment_raw_agents
    WHERE active_status = 'Active'
    GROUP BY hub_id
)
SELECT
    wa.hub_id,
    h.hub_name,
    wa.week_label,
    wa.total_attempts,
    aa.active_count AS active_agents,
    round(wa.total_attempts * 1.0 / (aa.active_count * 7), 2) AS daily_attempts_per_agent,
    round(((wa.total_attempts * 1.0 / (aa.active_count * 7)) / 40.0) * 100, 2) AS utilisation_pct,
    CASE WHEN (wa.total_attempts * 1.0 / (aa.active_count * 7)) > 34 THEN 'YES' ELSE 'NO' END AS above_target
FROM weekly_attempts wa
JOIN assessment_raw_hubs h ON wa.hub_id = h.hub_id
JOIN active_agents aa ON wa.hub_id = aa.hub_id
ORDER BY wa.hub_id, wa.week_label;
"""
cols, rows = run_query_to_csv(conn, q2_sql, out_dir / "q2_hub_utilisation.csv")
print("\n=== Q2 Hub Utilisation ===")
print(cols)
for row in rows: print(row)

# Q3: Hold Reasons
q3_sql = """
WITH hub_week2_holds AS (
    SELECT
        a.hub_id,
        count(*) AS total_holds_w2,
        sum(CASE WHEN l.hold_reason = 'Agent Time Shortage' THEN 1 ELSE 0 END) AS agent_side_total
    FROM assessment_raw_order_logs l
    JOIN assessment_raw_agents a ON l.agent_id = a.agent_id
    WHERE date(l.event_time) BETWEEN '2026-10-20' AND '2026-10-26'
      AND l.status = 'Hold'
    GROUP BY a.hub_id
)
SELECT
    h.hub_id,
    h.hub_name,
    t.total_holds_w2,
    t.agent_side_total,
    round(t.agent_side_total * 100.0 / t.total_holds_w2, 2) AS agent_side_share_pct
FROM hub_week2_holds t
JOIN assessment_raw_hubs h ON t.hub_id = h.hub_id
ORDER BY h.hub_id;
"""
cols, rows = run_query_to_csv(conn, q3_sql, out_dir / "q3_hold_reasons_summary.csv")
print("\n=== Q3 Hold Reasons Summary ===")
print(cols)
for row in rows: print(row)

# Q4: Held Orders Final Outcome
q4_sql = """
WITH held_orders AS (
    SELECT DISTINCT order_id
    FROM assessment_raw_order_logs
    WHERE status = 'Hold'
),
latest_logs AS (
    SELECT
        l.order_id,
        (SELECT l2.status FROM assessment_raw_order_logs l2
         WHERE l2.order_id = l.order_id
         ORDER BY l2.event_time DESC, l2.log_id DESC LIMIT 1) as final_status
    FROM held_orders l
),
order_outcomes AS (
    SELECT DISTINCT
        o.hub_id,
        ll.order_id,
        ll.final_status
    FROM latest_logs ll
    JOIN assessment_raw_orders o ON ll.order_id = o.order_id
)
SELECT
    h.hub_id,
    h.hub_name,
    count(DISTINCT oo.order_id) as total_held_orders,
    sum(CASE WHEN oo.final_status = 'Delivered' THEN 1 ELSE 0 END) as finally_delivered,
    sum(CASE WHEN oo.final_status = 'Returned' THEN 1 ELSE 0 END) as finally_returned,
    sum(CASE WHEN oo.final_status = 'Hold' THEN 1 ELSE 0 END) as still_on_hold,
    round(sum(CASE WHEN oo.final_status = 'Delivered' THEN 1 ELSE 0 END) * 100.0 / count(DISTINCT oo.order_id), 2) as delivered_share_pct,
    round(sum(CASE WHEN oo.final_status = 'Returned' THEN 1 ELSE 0 END) * 100.0 / count(DISTINCT oo.order_id), 2) as returned_share_pct,
    round(sum(CASE WHEN oo.final_status = 'Hold' THEN 1 ELSE 0 END) * 100.0 / count(DISTINCT oo.order_id), 2) as still_hold_share_pct
FROM order_outcomes oo
JOIN assessment_raw_hubs h ON oo.hub_id = h.hub_id
GROUP BY h.hub_id, h.hub_name
ORDER BY h.hub_id;
"""
cols, rows = run_query_to_csv(conn, q4_sql, out_dir / "q4_held_orders_outcome.csv")
print("\n=== Q4 Held Orders Final Outcome ===")
print(cols)
for row in rows: print(row)

# Q5: High-Return Agents
q5_sql = """
WITH agent_stats AS (
    SELECT
        a.agent_id,
        a.agent_name,
        a.hub_id,
        a.joining_date,
        (strftime('%s', '2026-10-26') - strftime('%s', a.joining_date)) / 86400 AS tenure_days,
        count(DISTINCT CASE WHEN l.status = 'Assigned' THEN l.order_id ELSE NULL END) as total_orders_assigned,
        count(DISTINCT CASE WHEN l.status = 'Returned' THEN l.order_id ELSE NULL END) as total_orders_returned
    FROM assessment_raw_agents a
    LEFT JOIN assessment_raw_order_logs l ON a.agent_id = l.agent_id
    WHERE a.active_status = 'Active'
    GROUP BY a.agent_id
)
SELECT
    agent_id,
    agent_name,
    hub_id,
    tenure_days,
    total_orders_assigned,
    total_orders_returned,
    round(total_orders_returned * 100.0 / NULLIF(total_orders_assigned, 0), 2) as return_ratio_pct
FROM agent_stats
WHERE tenure_days > 30 AND (total_orders_returned * 1.0 / NULLIF(total_orders_assigned, 0)) > 0.15
ORDER BY return_ratio_pct DESC;
"""
cols, rows = run_query_to_csv(conn, q5_sql, out_dir / "q5_high_return_agents.csv")
print("\n=== Q5 High Return Agents ===")
print(cols)
for row in rows: print(row)

# Q7: Forecast Staffing
q7_sql = """
WITH hist_stats AS (
    SELECT
        (SELECT count(*) FROM assessment_raw_order_logs WHERE status = 'Assigned') * 1.0 /
        (SELECT count(*) FROM assessment_raw_orders) as attempts_per_order
),
forecast AS (
    SELECT
        f.hub_id,
        f.week_start,
        f.expected_orders,
        f.expected_orders * (SELECT attempts_per_order FROM hist_stats) as req_attempts,
        (SELECT count(*) FROM assessment_raw_agents a WHERE a.hub_id = f.hub_id AND a.active_status = 'Active') as current_agents
    FROM assessment_raw_volume_forecast f
)
SELECT
    hub_id,
    week_start,
    expected_orders,
    round(req_attempts, 2) as req_attempts,
    current_agents,
    CAST(round(req_attempts / (34.0 * 7) + 0.49) AS INTEGER) as agents_needed,
    CAST(round(req_attempts / (34.0 * 7) + 0.49) AS INTEGER) - current_agents as staffing_gap
FROM forecast
ORDER BY hub_id, week_start;
"""
cols, rows = run_query_to_csv(conn, q7_sql, out_dir / "q7_forecast_staffing.csv")
print("\n=== Q7 Forecast Staffing ===")
print(cols)
for row in rows: print(row)

# Q6: Cost per Delivered Order
q6_sql = """
WITH weekly_metrics AS (
    SELECT
        a.hub_id,
        CASE
            WHEN date(l.event_time) BETWEEN '2026-10-13' AND '2026-10-19' THEN 'Week 1'
            WHEN date(l.event_time) BETWEEN '2026-10-20' AND '2026-10-26' THEN 'Week 2'
        END AS week_label,
        -- Count holds
        sum(CASE WHEN l.status = 'Hold' THEN 1 ELSE 0 END) as total_holds,
        -- Count returns
        sum(CASE WHEN l.status = 'Returned' THEN 1 ELSE 0 END) as total_returns,
        -- Count delivered orders (unique orders delivered)
        count(DISTINCT CASE WHEN l.status = 'Delivered' THEN l.order_id ELSE NULL END) as delivered_orders,
        -- Count active agents for salary
        (SELECT count(*) FROM assessment_raw_agents WHERE hub_id = a.hub_id AND active_status = 'Active') as active_agents
    FROM assessment_raw_order_logs l
    JOIN assessment_raw_agents a ON l.agent_id = a.agent_id
    WHERE date(l.event_time) BETWEEN '2026-10-13' AND '2026-10-26'
    GROUP BY a.hub_id, week_label
),
cost_calc AS (
    SELECT
        wm.hub_id,
        h.hub_name,
        wm.week_label,
        wm.delivered_orders,
        -- Hold penalties: 30 BDT per hold
        (wm.total_holds * 30) as hold_penalty_cost,
        -- Return penalties: 55 BDT per return
        (wm.total_returns * 55) as return_penalty_cost,
        -- Fixed salary: 650 BDT per agent per working day (7 days per week)
        (wm.active_agents * 650 * 7) as fixed_salary_cost,
        -- Total cost
        (wm.total_holds * 30) + (wm.total_returns * 55) + (wm.active_agents * 650 * 7) as total_cost
    FROM weekly_metrics wm
    JOIN assessment_raw_hubs h ON wm.hub_id = h.hub_id
)
SELECT
    hub_id,
    hub_name,
    week_label,
    delivered_orders,
    hold_penalty_cost,
    return_penalty_cost,
    fixed_salary_cost,
    total_cost,
    CASE WHEN delivered_orders > 0 THEN round(total_cost * 1.0 / delivered_orders, 2) ELSE NULL END as cost_per_delivered_order
FROM cost_calc
ORDER BY hub_id, week_label;
"""
cols, rows = run_query_to_csv(conn, q6_sql, out_dir / "q6_cost_per_delivered_order.csv")
print("\n=== Q6 Cost per Delivered Order ===")
print(cols)
for row in rows: print(row)

conn.close()
