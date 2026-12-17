-- Current schema definition, applied via Supabase MCP migration
-- create_assessment_raw_schema on 2026-12-18.
-- Do not reapply; see supabase/migrations/20261217203342_create_assessment_raw_schema.sql.
-- Source tables are isolated from public and are not granted to API roles.
BEGIN;

CREATE SCHEMA assessment_raw;
REVOKE ALL ON SCHEMA assessment_raw FROM PUBLIC, anon, authenticated;

CREATE TABLE assessment_raw.hubs (
    hub_id text PRIMARY KEY,
    hub_name text NOT NULL,
    cluster text NOT NULL
);

CREATE TABLE assessment_raw.agents (
    agent_id text PRIMARY KEY,
    agent_name text NOT NULL,
    hub_id text NOT NULL REFERENCES assessment_raw.hubs (hub_id),
    salary_type text NOT NULL,
    joining_date date NOT NULL,
    active_status text NOT NULL
);

CREATE TABLE assessment_raw.orders (
    order_id text PRIMARY KEY,
    hub_id text NOT NULL REFERENCES assessment_raw.hubs (hub_id),
    created_at timestamp without time zone NOT NULL,
    final_status text NOT NULL,
    cod_amount numeric NOT NULL,
    delivery_charge numeric NOT NULL
);

CREATE TABLE assessment_raw.order_logs (
    log_id text PRIMARY KEY,
    order_id text NOT NULL REFERENCES assessment_raw.orders (order_id),
    agent_id text NOT NULL REFERENCES assessment_raw.agents (agent_id),
    status text NOT NULL,
    hold_reason text,
    event_time timestamp without time zone NOT NULL,
    attempt_no integer NOT NULL CHECK (attempt_no BETWEEN 1 AND 3)
);

CREATE TABLE assessment_raw.costs (
    what text PRIMARY KEY,
    amount_bdt numeric NOT NULL,
    when_charged text NOT NULL
);

CREATE TABLE assessment_raw.volume_forecast (
    hub_id text NOT NULL REFERENCES assessment_raw.hubs (hub_id),
    week_start date NOT NULL,
    week_end date NOT NULL CHECK (week_end >= week_start),
    expected_orders integer NOT NULL CHECK (expected_orders >= 0),
    PRIMARY KEY (hub_id, week_start)
);

ALTER TABLE assessment_raw.hubs ENABLE ROW LEVEL SECURITY;
ALTER TABLE assessment_raw.agents ENABLE ROW LEVEL SECURITY;
ALTER TABLE assessment_raw.orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE assessment_raw.order_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE assessment_raw.costs ENABLE ROW LEVEL SECURITY;
ALTER TABLE assessment_raw.volume_forecast ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON ALL TABLES IN SCHEMA assessment_raw FROM PUBLIC, anon, authenticated;

COMMIT;
