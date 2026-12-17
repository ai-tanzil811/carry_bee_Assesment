import sqlite3
import pandas as pd
from pathlib import Path

db_path = Path("analysis.db")
conn = sqlite3.connect(db_path)

out_dir = Path("deliverables/sql_results")
out_dir.mkdir(parents=True, exist_ok=True)

# Q1: Daily agent productivity (first 20 rows) and hub summary
q1_sql = """
WITH daily_attempts AS (
    SELECT
        agent_id,
        date(event_time) AS attempt_date,
        status,
        hub_id
    FROM assessment_raw_order_logs
    WHERE date(event_time) BETWEEN '2026-10-13' AND '2026-10-26'
      AND status = 'Assigned'
)
SELECT
    a.agent_id,
    a.agent_name,
    d.attempt_date,
    d.hub_id,
    sum(CASE WHEN d.status = 'Assigned' THEN 1 ELSE 0 END) AS assigned,
    sum(CASE WHEN d.status = 'Delivered' THEN 1 ELSE 0 END) AS delivered,
    sum(CASE WHEN d.status = 'Hold' THEN 1 ELSE 0 END) AS held,
    sum(CASE WHEN d.status = 'Returned' THEN 1 ELSE 0 END) AS returned
FROM daily_attempts d
JOIN assessment_raw_agents a ON d.agent_id = a.agent_id AND a.active_status = 'Active'
GROUP BY a.agent_id, a.agent_name, d.attempt_date, d.hub_id
ORDER BY d.attempt_date, a.agent_id
LIMIT 20;
"""
df_q1 = pd.read_sql(q1_sql, conn)
df_q1.to_csv(out_dir / "q1_daily_productivity_sample.csv", index=False)
print("=== Q1 Daily Productivity (First 5 rows) ===")
print(df_q1.head())

# Q1 Hub summary (average deliveries per agent per day)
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
    round(avg(add.delivered_count), 2) AS avg_deliveries_per_agent_per_day
FROM agent_daily_deliv add
JOIN assessment_raw_hubs h ON add.hub_id = h.hub_id
GROUP BY h.hub_id, h.hub_name
ORDER BY h.hub_id;
"""
df_q1_hub = pd.read_sql(q1_hub_sql, conn)
df_q1_hub.to_csv(out_dir / "q1_hub_summary.csv", index=False)
print("\n=== Q1 Hub Summary (Average Deliveries per Agent per Day) ===")
print(df_q1_hub)

# Q2: Hub Utilisation in Week 1 and Week 2
q2_sql = """
WITH weekly_attempts AS (
    SELECT
        l.hub_id,
        CASE WHEN date(l.event_time) BETWEEN '2026-10-13' AND '2026-10-19' THEN 'Week 1'
             WHEN date(l.event_time) BETWEEN '2026-10-20' AND '2026-10-26' THEN 'Week 2' END AS week_label,
        count(*) AS total_attempts
    FROM assessment_raw_order_logs l
    WHERE date(l.event_time) BETWEEN '2026-10-13' AND '2026-10-26'
      AND l.status = 'Assigned'
    GROUP BY l.hub_id, week_label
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
    round((wa.total_attempts * 1.0 / (aa.active_count * 7)) / 40.0 * 100, 2) AS utilisation_pct,
    CASE WHEN (wa.total_attempts * 1.0 / (aa.active_count * 7)) > 34 THEN 'YES' ELSE 'NO' END AS above_target
FROM weekly_attempts wa
JOIN assessment_raw_hubs h ON wa.hub_id = h.hub_id
JOIN active_agents aa ON wa.hub_id = aa.hub_id
ORDER BY wa.hub_id, wa.week_label;
"""
df_q2 = pd.read_sql(q2_sql, conn)
df_q2.to_csv(out_dir / "q2_hub_utilisation.csv", index=False)
print("\n=== Q2 Hub Utilisation Week 1 & Week 2 ===")
print(df_q2)

# Q3: Hold Reasons in Week 2
q3_sql = """
WITH week2_holds AS (
    SELECT
        hub_id,
        hold_reason,
        count(*) AS hold_count,
        sum(CASE WHEN hold_reason = 'Agent Time Shortage' THEN 1 ELSE 0 END) AS agent_side_count
    FROM assessment_raw_order_logs
    WHERE date(event_time) BETWEEN '2026-10-20' AND '2026-10-26'
      AND status = 'Hold'
    GROUP BY hub_id, hold_reason
),
hub_week2_totals AS (
    SELECT
        hub_id,
        count(*) AS total_holds_w2,
        sum(CASE WHEN hold_reason = 'Agent Time Shortage' THEN 1 ELSE 0 END) AS agent_side_total
    FROM assessment_raw_order_logs
    WHERE date(event_time) BETWEEN '2026-10-20' AND '2026-10-26'
      AND status = 'Hold'
    GROUP BY hub_id
)
SELECT
    h.hub_id,
    h.hub_name,
    t.total_holds_w2,
    t.agent_side_total,
    round(t.agent_side_total * 100.0 / t.total_holds_w2, 2) AS agent_side_share_pct
FROM hub_week2_totals t
JOIN assessment_raw_hubs h ON t.hub_id = h.hub_id
ORDER BY h.hub_id;
"""
df_q3 = pd.read_sql(q3_sql, conn)
df_q3.to_csv(out_dir / "q3_hold_reasons.csv", index=False)
print("\n=== Q3 Hold Reasons Week 2 Summary ===")
print(df_q3)

conn.close()
print("\nSQL queries executed and exported successfully.")
PYEOF