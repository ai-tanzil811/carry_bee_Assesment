"""Read-only validation for the supplied assessment CSV files."""

import csv
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Dict, List, Mapping, Sequence, Tuple

from scripts.data_contract import (
    EXPECTED_FORECAST_WEEKS,
    TABLE_SPECS,
    TableSpec,
)
from typing import Iterator, List, Tuple, Any


MAX_ISSUES = 100


def _read_table(
    data_dir: Path, spec: TableSpec
) -> Tuple[List[Dict[str, str]], List[str]]:
    path = data_dir / spec.filename
    issues: List[str] = []
    if not path.is_file():
        return [], ["Missing required source file: {}".format(spec.filename)]

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source)
            headers = reader.fieldnames or []
            if tuple(headers) != spec.columns:
                issues.append(
                    "{}: expected columns {}; found {}".format(
                        spec.filename, ", ".join(spec.columns), ", ".join(headers)
                    )
                )
            rows = list(reader)
    except (OSError, UnicodeError, csv.Error) as error:
        return [], [
            "{}: could not read CSV ({})".format(
                spec.filename, type(error).__name__
            )
        ]

    return rows, issues


def duplicate_key_groups(
    rows: Sequence[Mapping[str, str]], columns: Sequence[str]
) -> int:
    counts = Counter(
        tuple(row.get(column, "") or "" for column in columns) for row in rows
    )
    return sum(1 for count in counts.values() if count > 1)


def orphan_row_count(
    rows: Sequence[Mapping[str, str]],
    column: str,
    referenced_values: Sequence[str],
) -> int:
    valid_values = set(referenced_values)
    return sum(1 for row in rows if row.get(column, "") not in valid_values)


def forecast_matrix_gap_count(
    rows: Sequence[Mapping[str, str]],
    hub_ids: Sequence[str],
    forecast_weeks: Sequence[Tuple[str, str]],
) -> int:
    expected = {
        (hub_id, week_start, week_end)
        for hub_id in hub_ids
        for week_start, week_end in forecast_weeks
    }
    observed = {
        (
            (row.get("hub_id") or "").strip(),
            (row.get("week_start") or "").strip(),
            (row.get("week_end") or "").strip(),
        )
        for row in rows
    }
    return len(expected - observed)


def inspect_datasets(data_dir: Path) -> Dict[str, object]:
    datasets: Dict[str, List[Dict[str, str]]] = {}
    report: Dict[str, object] = {}
    for table_name, spec in TABLE_SPECS.items():
        rows, _ = _read_table(data_dir, spec)
        datasets[table_name] = rows
        blank_counts = {
            column: sum(
                1 for row in rows if not (row.get(column) or "").strip()
            )
            for column in spec.columns
        }
        date_ranges: Dict[str, Dict[str, str]] = {}
        for column, date_format in spec.date_formats:
            parsed = []
            for row in rows:
                value = (row.get(column) or "").strip()
                if not value:
                    continue
                try:
                    parsed.append(datetime.strptime(value, date_format))
                except ValueError:
                    continue
            if parsed:
                date_ranges[column] = {
                    "min": min(parsed).strftime(date_format),
                    "max": max(parsed).strftime(date_format),
                }
        report[spec.filename] = {
            "rows": len(rows),
            "columns": list(spec.columns),
            "blank_counts": blank_counts,
            "date_ranges": date_ranges,
            "duplicate_key_groups": duplicate_key_groups(rows, spec.primary_key),
            "duplicate_full_rows": len(rows)
            - len(
                {
                    tuple(row.get(column, "") or "" for column in spec.columns)
                    for row in rows
                }
            ),
        }
    return report


def validate_datasets(data_dir: Path) -> Dict[str, object]:
    datasets: Dict[str, List[Dict[str, str]]] = {}
    issues: List[str] = []

    def add_issue(message: str) -> None:
        if len(issues) < MAX_ISSUES:
            issues.append(message)

    for table_name, spec in TABLE_SPECS.items():
        rows, read_issues = _read_table(data_dir, spec)
        datasets[table_name] = rows
        for issue in read_issues:
            add_issue(issue)

        date_formats = dict(spec.date_formats)
        allowed_values = dict(spec.allowed_values)
        required_columns = set(spec.columns) - set(spec.nullable_columns)

        for row_number, row in enumerate(rows, start=2):
            if row.get(None):
                add_issue(
                    "{} row {}: contains unexpected extra field(s)".format(
                        spec.filename, row_number
                    )
                )
            for column in required_columns:
                if column not in row or row.get(column) is None:
                    add_issue(
                        "{} row {}: column '{}' is missing from this record".format(
                            spec.filename, row_number, column
                        )
                    )
                    continue
                raw_value = row.get(column) or ""
                if raw_value and raw_value != raw_value.strip():
                    add_issue(
                        "{} row {}: column '{}' has surrounding whitespace".format(
                            spec.filename, row_number, column
                        )
                    )
                if not (row.get(column) or "").strip():
                    add_issue(
                        "{} row {}: required column '{}' is blank".format(
                            spec.filename, row_number, column
                        )
                    )
            for column in spec.nullable_columns:
                if column not in row or row.get(column) is None:
                    add_issue(
                        "{} row {}: column '{}' is missing from this record".format(
                            spec.filename, row_number, column
                        )
                    )
                    continue
                raw_value = row.get(column) or ""
                if raw_value and raw_value != raw_value.strip():
                    add_issue(
                        "{} row {}: column '{}' has surrounding whitespace".format(
                            spec.filename, row_number, column
                        )
                    )

            for column, date_format in date_formats.items():
                value = (row.get(column) or "").strip()
                if value:
                    try:
                        parsed = datetime.strptime(value, date_format)
                        if parsed.strftime(date_format) != value:
                            raise ValueError
                    except ValueError:
                        add_issue(
                            "{} row {}: '{}' has an invalid date/time format".format(
                                spec.filename, row_number, column
                            )
                        )

            for column in spec.decimal_columns:
                value = (row.get(column) or "").strip()
                if value:
                    try:
                        number = Decimal(value)
                        if not number.is_finite():
                            raise InvalidOperation
                        if number < 0:
                            add_issue(
                                "{} row {}: '{}' must not be negative".format(
                                    spec.filename, row_number, column
                                )
                            )
                    except InvalidOperation:
                        add_issue(
                            "{} row {}: '{}' is not a valid decimal".format(
                                spec.filename, row_number, column
                            )
                        )

            for column in spec.integer_columns:
                value = (row.get(column) or "").strip()
                if value:
                    try:
                        number = int(value)
                        if column == "attempt_no" and not 1 <= number <= 3:
                            add_issue(
                                "{} row {}: attempt_no must be between 1 and 3".format(
                                    spec.filename, row_number
                                )
                            )
                        if column == "expected_orders" and number < 0:
                            add_issue(
                                "{} row {}: expected_orders must not be negative".format(
                                    spec.filename, row_number
                                )
                            )
                    except ValueError:
                        add_issue(
                            "{} row {}: '{}' is not a valid integer".format(
                                spec.filename, row_number, column
                            )
                        )

            for column, choices in allowed_values.items():
                value = (row.get(column) or "").strip()
                if value and value not in choices:
                    add_issue(
                        "{} row {}: '{}' has an unsupported value".format(
                            spec.filename, row_number, column
                        )
                    )

            if table_name == "order_logs":
                status = (row.get("status") or "").strip()
                reason = (row.get("hold_reason") or "").strip()
                if status == "Hold" and not reason:
                    add_issue(
                        "{} row {}: Hold event has no hold_reason".format(
                            spec.filename, row_number
                        )
                    )
                elif status and status != "Hold" and reason:
                    add_issue(
                        "{} row {}: non-Hold event has a hold_reason".format(
                            spec.filename, row_number
                        )
                    )

        duplicate_groups = duplicate_key_groups(rows, spec.primary_key)
        if duplicate_groups:
            add_issue(
                "{}: {} duplicate primary-key group(s) for {}".format(
                    spec.filename, duplicate_groups, ", ".join(spec.primary_key)
                )
            )

    for table_name, spec in TABLE_SPECS.items():
        for child_column, parent_table, parent_column in spec.foreign_keys:
            parent_rows = datasets.get(parent_table, [])
            parent_values = [row.get(parent_column, "") for row in parent_rows]
            orphan_count = orphan_row_count(
                datasets.get(table_name, []), child_column, parent_values
            )
            if orphan_count:
                add_issue(
                    "{}.{}: {} row(s) reference missing {}.{}".format(
                        table_name,
                        child_column,
                        orphan_count,
                        parent_table,
                        parent_column,
                    )
                )

    forecast_rows = datasets.get("volume_forecast", [])
    observed_weeks = {
        ((row.get("week_start") or "").strip(), (row.get("week_end") or "").strip())
        for row in forecast_rows
    }
    if observed_weeks != set(EXPECTED_FORECAST_WEEKS):
        add_issue(
            "volume_forecast: week windows do not match the four periods in the assessment brief"
        )
    hub_ids = [
        row.get("hub_id", "")
        for row in datasets.get("hubs", [])
        if row.get("hub_id", "").strip()
    ]
    missing_forecast_rows = forecast_matrix_gap_count(
        forecast_rows, hub_ids, EXPECTED_FORECAST_WEEKS
    )
    if missing_forecast_rows:
        add_issue(
            "volume_forecast: {} hub/week combination(s) are missing".format(
                missing_forecast_rows
            )
        )

    logs = datasets.get("order_logs", [])
    if logs:
        attempts = []
        for row in logs:
            try:
                attempts.append(int(row.get("attempt_no", "")))
            except ValueError:
                continue
        if attempts and (min(attempts) < 1 or max(attempts) > 3):
            add_issue("order_logs: attempt_no values fall outside the expected 1-3 range")

    row_counts = {
        spec.filename: len(datasets.get(table_name, []))
        for table_name, spec in TABLE_SPECS.items()
    }
    if len(issues) == MAX_ISSUES:
        issues.append("Further validation issues omitted after reaching the reporting limit.")

    return {
        "valid": not issues,
        "row_counts": row_counts,
        "issues": issues,
    }


def _typed_source_rows(source_path: Path, spec: TableSpec) -> Iterator[List[Any]]:
    """Parse CSV rows and convert values to appropriate Python types based on spec."""
    import csv
    from decimal import Decimal, InvalidOperation
    from datetime import datetime

    date_formats = dict(spec.date_formats)
    decimal_columns = set(spec.decimal_columns)
    integer_columns = set(spec.integer_columns)

    with source_path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source)
        headers = next(reader, None)
        if headers is None:
            return
        col_indices = {name: idx for idx, name in enumerate(headers)}

        for row in reader:
            if not row:
                continue
            values = []
            for column in spec.columns:
                idx = col_indices.get(column, -1)
                if idx >= 0 and idx < len(row):
                    raw_value = row[idx]
                else:
                    raw_value = ""

                value = raw_value.strip() if raw_value else ""

                if not value and column in spec.nullable_columns:
                    values.append(None)
                elif not value:
                    values.append(None)
                elif column in date_formats:
                    try:
                        values.append(datetime.strptime(value, date_formats[column]))
                    except ValueError:
                        values.append(None)
                elif column in decimal_columns:
                    try:
                        values.append(Decimal(value))
                    except InvalidOperation:
                        values.append(None)
                elif column in integer_columns:
                    try:
                        values.append(int(value))
                    except ValueError:
                        values.append(None)
                else:
                    values.append(value)
            yield values
