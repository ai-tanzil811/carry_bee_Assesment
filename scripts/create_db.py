import sqlite3
import csv
from pathlib import Path

db_path = Path("analysis.db")
if db_path.exists():
    db_path.unlink()

conn = sqlite3.connect(db_path)
cur = conn.cursor()

# Create tables matching the assessment_raw schema
cur.execute('''CREATE TABLE assessment_raw_hubs (
    hub_id text PRIMARY KEY,
    hub_name text NOT NULL,
    cluster text NOT NULL
)''')

cur.execute('''CREATE TABLE assessment_raw_agents (
    agent_id text PRIMARY KEY,
    agent_name text NOT NULL,
    hub_id text NOT NULL,
    salary_type text NOT NULL,
    joining_date text NOT NULL,
    active_status text NOT NULL
)''')

cur.execute('''CREATE TABLE assessment_raw_orders (
    order_id text PRIMARY KEY,
    hub_id text NOT NULL,
    created_at text NOT NULL,
    final_status text NOT NULL,
    cod_amount numeric NOT NULL,
    delivery_charge numeric NOT NULL
)''')

cur.execute('''CREATE TABLE assessment_raw_order_logs (
    log_id text PRIMARY KEY,
    order_id text NOT NULL,
    agent_id text NOT NULL,
    status text NOT NULL,
    hold_reason text,
    event_time text NOT NULL,
    attempt_no integer NOT NULL
)''')

cur.execute('''CREATE TABLE assessment_raw_costs (
    what text PRIMARY KEY,
    amount_bdt numeric NOT NULL,
    when_charged text NOT NULL
)''')

cur.execute('''CREATE TABLE assessment_raw_volume_forecast (
    hub_id text NOT NULL,
    week_start text NOT NULL,
    week_end text NOT NULL,
    expected_orders integer NOT NULL,
    PRIMARY KEY (hub_id, week_start)
)''')

# Load hubs
with open('data/raw/hubs.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        cur.execute("INSERT INTO assessment_raw_hubs VALUES (?,?,?)",
                    (row['hub_id'], row['hub_name'], row['cluster']))

# Load agents
with open('data/raw/agents.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        cur.execute("INSERT INTO assessment_raw_agents VALUES (?,?,?,?,?,?)",
                    (row['agent_id'], row['agent_name'], row['hub_id'],
                     row['salary_type'], row['joining_date'], row['active_status']))

# Load orders
with open('data/raw/orders.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        cur.execute("INSERT INTO assessment_raw_orders VALUES (?,?,?,?,?,?)",
                    (row['order_id'], row['hub_id'], row['created_at'],
                     row['final_status'], row['cod_amount'], row['delivery_charge']))

# Load order_logs
with open('data/raw/order_logs.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        cur.execute("INSERT INTO assessment_raw_order_logs VALUES (?,?,?,?,?,?,?)",
                    (row['log_id'], row['order_id'], row['agent_id'],
                     row['status'], row['hold_reason'], row['event_time'], row['attempt_no']))

# Load costs
with open('data/raw/costs.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        cur.execute("INSERT INTO assessment_raw_costs VALUES (?,?,?)",
                    (row['what'], row['amount_bdt'], row['when_charged']))

# Load volume_forecast
with open('data/raw/volume_forecast.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        cur.execute("INSERT INTO assessment_raw_volume_forecast VALUES (?,?,?,?)",
                    (row['hub_id'], row['week_start'], row['week_end'], row['expected_orders']))

conn.commit()

# Verify row counts
tables = ['assessment_raw_hubs', 'assessment_raw_agents', 'assessment_raw_orders',
          'assessment_raw_order_logs', 'assessment_raw_costs', 'assessment_raw_volume_forecast']
for t in tables:
    cur.execute(f"SELECT count(*) FROM {t}")
    print(f"{t}: {cur.fetchone()[0]} rows")

conn.close()
print("\nDatabase created successfully at analysis.db")