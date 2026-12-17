"""
Test suite for metric calculations, date boundaries, latest-event logic,
staffing rounding, and budget constraints.
"""
import pytest
import pandas as pd
import numpy as np
from datetime import date, datetime, timedelta
import sys
import os

# Add scripts to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from data_contract import (
    TABLE_SPECS,
)


class TestDataContracts:
    """Test data contract validation against raw CSVs using TABLE_SPECS."""

    def test_agents_schema(self):
        df = pd.read_csv('data/raw/agents.csv')
        spec = TABLE_SPECS['agents']
        assert list(df.columns) == list(spec.columns)
        assert df[spec.primary_key].is_unique
        assert df['hub_id'].isin(['H01','H02','H03','H04','H05','H06']).all()
        assert df['salary_type'].isin(['Fixed','Variable']).all()
        assert df['active_status'].isin(['Active','Inactive']).all()
        assert len(df) == 64
        assert (df['active_status'] == 'Active').sum() == 63
        assert (df['active_status'] == 'Inactive').sum() == 1

    def test_hubs_schema(self):
        df = pd.read_csv('data/raw/hubs.csv')
        spec = TABLE_SPECS['hubs']
        assert list(df.columns) == list(spec.columns)
        assert df[spec.primary_key].is_unique
        assert len(df) == 6

    def test_orders_schema(self):
        df = pd.read_csv('data/raw/orders.csv')
        spec = TABLE_SPECS['orders']
        assert list(df.columns) == list(spec.columns)
        assert df[spec.primary_key].is_unique
        assert df['final_status'].isin(['Delivered','Hold','Returned']).all()
        assert len(df) == 22789
        df['created_at'] = pd.to_datetime(df['created_at'])
        assert df['created_at'].min() >= pd.Timestamp('2026-10-13')
        assert df['created_at'].max() <= pd.Timestamp('2026-10-26')

    def test_order_logs_schema(self):
        df = pd.read_csv('data/raw/order_logs.csv')
        spec = TABLE_SPECS['order_logs']
        assert list(df.columns) == list(spec.columns)
        assert df[spec.primary_key].is_unique
        assert df['status'].isin(['Assigned','Delivered','Hold','Returned']).all()
        assert df['attempt_no'].between(1, 3).all()
        non_hold = df[df['status'] != 'Hold']
        assert non_hold['hold_reason'].isna().all() | (non_hold['hold_reason'] == '').all()
        assert len(df) == 51190

    def test_volume_forecast_schema(self):
        df = pd.read_csv('data/raw/volume_forecast.csv')
        spec = TABLE_SPECS['volume_forecast']
        assert list(df.columns) == list(spec.columns)
        assert len(df) == 24
        assert df['hub_id'].isin(['H01','H02','H03','H04','H05','H06']).all()
        df['week_start'] = pd.to_datetime(df['week_start'])
        expected_weeks = pd.to_datetime(['2026-10-27','2026-11-03','2026-11-10','2026-11-17'])
        assert set(df['week_start'].unique()) == set(expected_weeks)

    def test_costs_schema(self):
        df = pd.read_csv('data/raw/costs.csv')
        spec = TABLE_SPECS['costs']
        assert list(df.columns) == list(spec.columns)
        assert len(df) == 5
        cost_map = dict(zip(df['what'], df['amount_bdt']))
        assert cost_map['A hold'] == 30
        assert cost_map['A return'] == 55
        assert cost_map['Hiring a new agent'] == 5000
        assert cost_map['Moving an agent to another hub'] == 2000
        assert cost_map['Hold reduction programme'] == 15000


class TestDateBoundaries:
    """Test explicit date boundaries and week definitions."""

    WEEK1_START = date(2026, 10, 13)
    WEEK1_END = date(2026, 10, 19)
    WEEK2_START = date(2026, 10, 20)
    WEEK2_END = date(2026, 10, 26)
    FORECAST_START = date(2026, 10, 27)
    FORECAST_END = date(2026, 11, 23)
    EARLY_WARNING_START = date(2026, 10, 27)
    EARLY_WARNING_END = date(2026, 11, 9)

    def test_week1_dates(self):
        orders = pd.read_csv('data/raw/orders.csv')
        orders['created_at'] = pd.to_datetime(orders['created_at']).dt.date
        week1_orders = orders[(orders['created_at'] >= self.WEEK1_START) & (orders['created_at'] <= self.WEEK1_END)]
        assert len(week1_orders) > 0

    def test_week2_dates(self):
        orders = pd.read_csv('data/raw/orders.csv')
        orders['created_at'] = pd.to_datetime(orders['created_at']).dt.date
        week2_orders = orders[(orders['created_at'] >= self.WEEK2_START) & (orders['created_at'] <= self.WEEK2_END)]
        assert len(week2_orders) > 0

    def test_no_orders_outside_range(self):
        orders = pd.read_csv('data/raw/orders.csv')
        orders['created_at'] = pd.to_datetime(orders['created_at']).dt.date
        assert orders['created_at'].min() >= self.WEEK1_START
        assert orders['created_at'].max() <= self.WEEK2_END

    def test_forecast_weeks(self):
        forecast = pd.read_csv('data/raw/volume_forecast.csv')
        forecast['week_start'] = pd.to_datetime(forecast['week_start']).dt.date
        expected = [date(2026,10,27), date(2026,11,3), date(2026,11,10), date(2026,11,17)]
        assert sorted(forecast['week_start'].unique()) == expected


class TestLatestEventLogic:
    """Test that final order outcomes use latest chronological event, not every historical Hold."""

    def test_latest_event_per_order(self):
        logs = pd.read_csv('data/raw/order_logs.csv')
        logs['event_time'] = pd.to_datetime(logs['event_time'])
        # Get latest event per order
        latest = logs.sort_values('event_time').groupby('order_id').last().reset_index()
        # Each order should have exactly one latest event
        assert len(latest) == logs['order_id'].nunique()
        # Latest status should match orders.final_status
        orders = pd.read_csv('data/raw/orders.csv')[['order_id', 'final_status']]
        merged = latest.merge(orders, on='order_id')
        # Note: order_logs statuses are Assigned/Delivered/Hold/Returned
        # orders.final_status are Delivered/Hold/Returned
        # They should align for Delivered/Returned; Hold in logs may become Delivered/Returned in final
        delivered_in_logs = merged[merged['status'] == 'Delivered']
        assert (delivered_in_logs['final_status'] == 'Delivered').all()

    def test_no_double_count_holds(self):
        """Verify we don't count every historical Hold as a final outcome."""
        logs = pd.read_csv('data/raw/order_logs.csv')
        hold_logs = logs[logs['status'] == 'Hold']
        orders = pd.read_csv('data/raw/orders.csv')
        final_holds = orders[orders['final_status'] == 'Hold']
        # Number of final Hold orders should be <= number of hold log events
        # (an order can have multiple holds but only one final Hold status)
        assert len(final_holds) <= len(hold_logs)
        # And typically much less
        assert len(final_holds) < len(hold_logs) * 0.5


class TestUtilisationCalculation:
    """Test utilisation = attempts / (active_agents × 7 days) with 85% target."""

    def test_standard_capacity(self):
        """Standard capacity = 40 attempts/agent/day."""
        STANDARD_CAPACITY = 40
        PLANNING_TARGET_PCT = 0.85
        PLANNING_TARGET = STANDARD_CAPACITY * PLANNING_TARGET_PCT
        assert PLANNING_TARGET == 34

    def test_utilisation_formula(self):
        """Utilisation = total_attempts / (active_agents * 7 days * 40)"""
        # This is the formula used in Q2 SQL
        # We verify the components exist in data
        agents = pd.read_csv('data/raw/agents.csv')
        active_agents = agents[agents['active_status'] == 'Active']
        hub_counts = active_agents.groupby('hub_id').size()
        # Each hub should have active agents
        assert (hub_counts > 0).all()

    def test_week2_utilisation_values(self):
        """Verify Q2 Week 2 utilisation results match expected."""
        # From deliverables/sql_results/q2_hub_utilisation.csv
        expected_w2 = {
            'H01': 88.64,
            'H02': 56.17,
            'H03': 90.80,
            'H04': 95.87,
            'H05': 71.49,
            'H06': 80.36
        }
        df = pd.read_csv('deliverables/sql_results/q2_hub_utilisation.csv')
        for _, row in df[df['week'] == 'Week 2'].iterrows():
            hub = row['hub_id']
            util = row['utilisation_pct']
            assert abs(util - expected_w2[hub]) < 0.02, f"{hub}: expected {expected_w2[hub]}, got {util}"


class TestStaffingRounding:
    """Test staffing formula: CEILING(required_attempts / (34 * operating_days))."""

    def test_staffing_formula(self):
        """CEILING(required_attempts / (34 * 7)) for weekly staffing."""
        PLANNING_TARGET_DAILY = 34
        OPERATING_DAYS_PER_WEEK = 7
        WEEKLY_CAPACITY_PER_AGENT = PLANNING_TARGET_DAILY * OPERATING_DAYS_PER_WEEK  # 238
        assert WEEKLY_CAPACITY_PER_AGENT == 238

    def test_ceiling_rounding(self):
        """Staffing must use CEILING, not round."""
        import math
        # Example: 477 required attempts / 238 = 2.004 → CEILING = 3 agents
        required = 477
        agents = math.ceil(required / 238)
        assert agents == 3
        # 476 / 238 = 2.0 → CEILING = 2
        required = 476
        agents = math.ceil(required / 238)
        assert agents == 2

    def test_q7_staffing_gaps(self):
        """Verify Q7 forecast staffing gaps match expected values."""
        expected_gaps = {
            'H01': [2, 2, 3, 2],  # Week 1-4
            'H02': [-3, -3, -3, -3],
            'H03': [-1, -1, -1, -1],
            'H04': [2, 2, 3, 2],
            'H05': [-1, -1, -1, -1],
            'H06': [0, 0, 1, 0]
        }
        df = pd.read_csv('deliverables/sql_results/q7_forecast_staffing.csv')
        for hub, gaps in expected_gaps.items():
            hub_data = df[df['hub_id'] == hub].sort_values('week_start')
            actual = hub_data['agent_gap'].tolist()
            assert actual == gaps, f"{hub}: expected {gaps}, got {actual}"


class TestBudgetConstraints:
    """Test budget constraint: total ≤ BDT 70,000."""

    def test_budget_scenario_e(self):
        """Scenario E: 2 hires + 1 transfer + 1 hold-reduction = BDT 63,400 committed."""
        hiring_fee = 5000
        transfer_fee = 2000
        hold_reduction = 15000
        daily_salary = 650
        operating_days_month1 = 28  # 4 weeks × 7 days
        num_hires = 2

        one_time = (num_hires * hiring_fee) + transfer_fee + hold_reduction
        month1_salary = num_hires * daily_salary * operating_days_month1
        total_committed = one_time + month1_salary

        assert one_time == 27000
        assert month1_salary == 36400
        assert total_committed == 63400
        assert total_committed <= 70000
        remaining = 70000 - total_committed
        assert remaining == 6600

    def test_budget_exceeds_with_3_hires(self):
        """3 hires + transfer + hold-reduction exceeds budget."""
        hiring_fee = 5000
        transfer_fee = 2000
        hold_reduction = 15000
        daily_salary = 650
        operating_days_month1 = 28
        num_hires = 3

        one_time = (num_hires * hiring_fee) + transfer_fee + hold_reduction
        month1_salary = num_hires * daily_salary * operating_days_month1
        total = one_time + month1_salary

        assert total == 86600
        assert total > 70000


class TestAttemptsPerOrderFactor:
    """Test empirically measured attempts-per-order factor (not assuming 1:1)."""

    def test_attempts_per_order_from_data(self):
        """Q7 uses required_attempts = expected_orders * attempts_per_order_factor."""
        # From Q7 SQL: attempts_per_order_factor = avg(attempts_per_order) from historical
        logs = pd.read_csv('data/raw/order_logs.csv')
        orders = pd.read_csv('data/raw/orders.csv')

        # Get final attempt per order (latest log)
        logs['event_time'] = pd.to_datetime(logs['event_time'])
        latest = logs.sort_values('event_time').groupby('order_id').last().reset_index()

        # Join with orders to get delivered orders
        delivered_orders = orders[orders['final_status'] == 'Delivered']['order_id']
        delivered_latest = latest[latest['order_id'].isin(delivered_orders)]

        # Average attempt_no for delivered orders
        avg_attempts = delivered_latest['attempt_no'].mean()
        # Should be > 1 (since some orders need multiple attempts)
        assert avg_attempts > 1.0
        assert avg_attempts < 2.0  # Reasonable upper bound


class TestCostPerDeliveredOrder:
    """Test cost per delivered order = attributable costs / delivered orders."""

    def test_cost_categories_included(self):
        """Cost categories: hold penalties + return penalties + fixed salary + variable pay."""
        costs = pd.read_csv('data/raw/costs.csv')
        cost_map = dict(zip(costs['cost_type'], costs['amount_bdt']))

        # These are the cost types we have
        assert 'hold_penalty' in cost_map
        assert 'return_penalty' in cost_map
        assert 'hiring_fee' in cost_map
        assert 'transfer_fee' in cost_map
        assert 'hold_reduction_programme' in cost_map

    def test_q6_cost_values(self):
        """Verify Q6 Week 2 cost per delivered order values."""
        expected_w2 = {
            'H01': 25.46,
            'H02': 37.77,
            'H03': 46.24,
            'H04': 25.19,
            'H05': 38.54,
            'H06': 27.87
        }
        df = pd.read_csv('deliverables/sql_results/q6_cost_per_delivered_order.csv')
        for _, row in df[df['week'] == 'Week 2'].iterrows():
            hub = row['hub_id']
            cost = row['cost_per_delivered_order']
            assert abs(cost - expected_w2[hub]) < 0.02, f"{hub}: expected {expected_w2[hub]}, got {cost}"


class TestFKIntegrity:
    """Test foreign key integrity across datasets."""

    def test_agents_hub_fk(self):
        agents = pd.read_csv('data/raw/agents.csv')
        hubs = pd.read_csv('data/raw/hubs.csv')
        assert agents['hub_id'].isin(hubs['hub_id']).all()

    def test_orders_hub_fk(self):
        orders = pd.read_csv('data/raw/orders.csv')
        hubs = pd.read_csv('data/raw/hubs.csv')
        assert orders['hub_id'].isin(hubs['hub_id']).all()

    def test_order_logs_order_fk(self):
        logs = pd.read_csv('data/raw/order_logs.csv')
        orders = pd.read_csv('data/raw/orders.csv')
        assert logs['order_id'].isin(orders['order_id']).all()

    def test_order_logs_agent_fk(self):
        logs = pd.read_csv('data/raw/order_logs.csv')
        agents = pd.read_csv('data/raw/agents.csv')
        assert logs['agent_id'].isin(agents['agent_id']).all()

    def test_forecast_hub_fk(self):
        forecast = pd.read_csv('data/raw/volume_forecast.csv')
        hubs = pd.read_csv('data/raw/hubs.csv')
        assert forecast['hub_id'].isin(hubs['hub_id']).all()

    def test_no_orphan_rows(self):
        """No orphan rows in any FK relationship."""
        # Already tested above; this is a summary assertion
        pass


class TestReturnRatioDenominator:
    """Test attempt-based return ratio vs unique-order return rate distinction."""

    def test_attempt_based_return_ratio(self):
        """Q5 uses attempt-based return ratio: returns / attempts per agent."""
        logs = pd.read_csv('data/raw/order_logs.csv')
        agents = pd.read_csv('data/raw/agents.csv')

        # Agent attempts = Assigned logs
        attempts = logs[logs['status'] == 'Assigned'].groupby('agent_id').size().reset_index(name='attempts')
        # Agent returns = Returned logs
        returns = logs[logs['status'] == 'Returned'].groupby('agent_id').size().reset_index(name='returns')

        merged = attempts.merge(returns, on='agent_id', how='left').fillna(0)
        merged['return_ratio'] = merged['returns'] / merged['attempts']

        # High return agents from Q5 (all at H05)
        high_return = merged[merged['return_ratio'] > 0.15].sort_values('return_ratio', ascending=False)
        # Should have at least 3 agents with high return ratios
        assert len(high_return) >= 3
        # Top 3 should be at H05
        top3_agents = high_return.head(3).merge(agents[['agent_id', 'hub_id']], on='agent_id')
        assert (top3_agents['hub_id'] == 'H05').all()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])