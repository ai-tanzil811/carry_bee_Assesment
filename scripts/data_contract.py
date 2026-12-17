"""Source-file contracts for the CarryBee assessment datasets."""

from typing import Dict, NamedTuple, Tuple


SCHEMA_NAME = "assessment_raw"
EXPECTED_FORECAST_WEEKS = (
    ("2026-10-27", "2026-11-02"),
    ("2026-11-03", "2026-11-09"),
    ("2026-11-10", "2026-11-16"),
    ("2026-11-17", "2026-11-23"),
)


class TableSpec(NamedTuple):
    filename: str
    columns: Tuple[str, ...]
    primary_key: Tuple[str, ...]
    nullable_columns: Tuple[str, ...] = ()
    date_formats: Tuple[Tuple[str, str], ...] = ()
    decimal_columns: Tuple[str, ...] = ()
    integer_columns: Tuple[str, ...] = ()
    allowed_values: Tuple[Tuple[str, Tuple[str, ...]], ...] = ()
    foreign_keys: Tuple[Tuple[str, str, str], ...] = ()


TABLE_SPECS: Dict[str, TableSpec] = {
    "hubs": TableSpec(
        filename="hubs.csv",
        columns=("hub_id", "hub_name", "cluster"),
        primary_key=("hub_id",),
    ),
    "agents": TableSpec(
        filename="agents.csv",
        columns=(
            "agent_id",
            "agent_name",
            "hub_id",
            "salary_type",
            "joining_date",
            "active_status",
        ),
        primary_key=("agent_id",),
        date_formats=(("joining_date", "%Y-%m-%d"),),
        allowed_values=(
            ("salary_type", ("Fixed", "Variable")),
            ("active_status", ("Active", "Inactive")),
        ),
        foreign_keys=(("hub_id", "hubs", "hub_id"),),
    ),
    "orders": TableSpec(
        filename="orders.csv",
        columns=(
            "order_id",
            "hub_id",
            "created_at",
            "final_status",
            "cod_amount",
            "delivery_charge",
        ),
        primary_key=("order_id",),
        date_formats=(("created_at", "%Y-%m-%d %H:%M:%S"),),
        decimal_columns=("cod_amount", "delivery_charge"),
        allowed_values=(
            ("final_status", ("Delivered", "Hold", "Returned")),
        ),
        foreign_keys=(("hub_id", "hubs", "hub_id"),),
    ),
    "order_logs": TableSpec(
        filename="order_logs.csv",
        columns=(
            "log_id",
            "order_id",
            "agent_id",
            "status",
            "hold_reason",
            "event_time",
            "attempt_no",
        ),
        primary_key=("log_id",),
        nullable_columns=("hold_reason",),
        date_formats=(("event_time", "%Y-%m-%d %H:%M:%S"),),
        integer_columns=("attempt_no",),
        allowed_values=(
            ("status", ("Assigned", "Delivered", "Hold", "Returned")),
            (
                "hold_reason",
                (
                    "Address Incomplete",
                    "Agent Time Shortage",
                    "Customer Rescheduled",
                    "Customer Unreachable",
                    "Late Dispatch",
                    "Not Attempted",
                ),
            ),
        ),
        foreign_keys=(
            ("order_id", "orders", "order_id"),
            ("agent_id", "agents", "agent_id"),
        ),
    ),
    "costs": TableSpec(
        filename="costs.csv",
        columns=("what", "amount_bdt", "when_charged"),
        primary_key=("what",),
        decimal_columns=("amount_bdt",),
    ),
    "volume_forecast": TableSpec(
        filename="volume_forecast.csv",
        columns=("hub_id", "week_start", "week_end", "expected_orders"),
        primary_key=("hub_id", "week_start"),
        date_formats=(
            ("week_start", "%Y-%m-%d"),
            ("week_end", "%Y-%m-%d"),
        ),
        integer_columns=("expected_orders",),
        foreign_keys=(("hub_id", "hubs", "hub_id"),),
    ),
}

IMPORT_ORDER = (
    "hubs",
    "agents",
    "orders",
    "order_logs",
    "costs",
    "volume_forecast",
)
