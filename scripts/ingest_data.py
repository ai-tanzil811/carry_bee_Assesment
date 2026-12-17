"""Preflight or explicitly load validated source CSVs into assessment_raw."""

import argparse
import csv
import json
import os
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, Iterator, Tuple

from scripts.data_contract import IMPORT_ORDER, SCHEMA_NAME, TABLE_SPECS
from scripts.data_contract import TableSpec
from scripts.data_validation import validate_datasets


DATABASE_URL_VARIABLE = "CARRYBEE_DATABASE_URL"


def _typed_source_rows(
    source_path: Path, spec: TableSpec
) -> Iterator[Tuple[Any, ...]]:
    date_formats = dict(spec.date_formats)
    decimal_columns = set(spec.decimal_columns)
    integer_columns = set(spec.integer_columns)
    nullable_columns = set(spec.nullable_columns)

    with source_path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        for row in reader:
            values = []
            for column in spec.columns:
                raw_value = row.get(column) or ""
                value = raw_value.strip()
                if column in nullable_columns and not value:
                    values.append(None)
                elif column in date_formats:
                    parsed = datetime.strptime(value, date_formats[column])
                    if parsed.strftime(date_formats[column]) != value:
                        raise ValueError(
                            "Validated date format changed before ingest."
                        )
                    values.append(parsed if "%H" in date_formats[column] else parsed.date())
                elif column in decimal_columns:
                    values.append(Decimal(value))
                elif column in integer_columns:
                    values.append(int(value))
                else:
                    values.append(raw_value)
            yield tuple(values)


def _load_into_database(data_dir: Path, expected_rows: Dict[str, int]) -> None:
    try:
        import psycopg
        from psycopg import sql
    except ImportError:
        raise SystemExit(
            "Database loading requires psycopg. Install requirements-ingest.txt first."
        ) from None

    database_url = os.environ.get(DATABASE_URL_VARIABLE)
    if not database_url:
        raise SystemExit(
            "{} is not set; no database connection was attempted.".format(
                DATABASE_URL_VARIABLE
            )
        )

    with psycopg.connect(database_url) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT to_regnamespace(%s)", (SCHEMA_NAME,))
            if cursor.fetchone()[0] is None:
                raise RuntimeError(
                    "Schema '{}' is absent. Review and apply "
                    "sql/assessment_raw_schema.sql separately first.".format(
                        SCHEMA_NAME
                    )
                )

            for table_name in IMPORT_ORDER:
                cursor.execute(
                    "SELECT to_regclass(%s)",
                    ("{}.{}".format(SCHEMA_NAME, table_name),),
                )
                if cursor.fetchone()[0] is None:
                    raise RuntimeError(
                        "Required target table '{}.{}' is absent.".format(
                            SCHEMA_NAME, table_name
                        )
                    )
                relation = sql.Identifier(SCHEMA_NAME, table_name)
                cursor.execute(
                    sql.SQL("SELECT count(*) FROM {}").format(relation)
                )
                existing_rows = cursor.fetchone()[0]
                if existing_rows != 0:
                    raise RuntimeError(
                        "Refusing to append or overwrite: {}.{} has {} row(s). "
                        "All target tables must be empty.".format(
                            SCHEMA_NAME, table_name, existing_rows
                        )
                    )

            for table_name in IMPORT_ORDER:
                spec = TABLE_SPECS[table_name]
                relation = sql.Identifier(SCHEMA_NAME, table_name)
                columns = sql.SQL(", ").join(
                    sql.Identifier(column) for column in spec.columns
                )
                placeholders = sql.SQL(", ").join(
                    sql.Placeholder() for _ in spec.columns
                )
                statement = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
                    relation, columns, placeholders
                )
                source_path = data_dir / spec.filename
                cursor.executemany(
                    statement, _typed_source_rows(source_path, spec)
                )

            for table_name in IMPORT_ORDER:
                relation = sql.Identifier(SCHEMA_NAME, table_name)
                cursor.execute(
                    sql.SQL("SELECT count(*) FROM {}").format(relation)
                )
                loaded_rows = cursor.fetchone()[0]
                expected_count = expected_rows[TABLE_SPECS[table_name].filename]
                if loaded_rows != expected_count:
                    raise RuntimeError(
                        "Row-count mismatch for {}.{}: expected {}, found {}.".format(
                            SCHEMA_NAME, table_name, expected_count, loaded_rows
                        )
                    )

    print("Import committed. Verified row counts:")
    for table_name in IMPORT_ORDER:
        filename = TABLE_SPECS[table_name].filename
        print("  {}.{}: {}".format(SCHEMA_NAME, table_name, expected_rows[filename]))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "data" / "raw",
        help="Directory containing the unmodified source CSV files.",
    )
    parser.add_argument(
        "--load",
        action="store_true",
        help="Write CSV rows to the database; requires --confirm-write.",
    )
    parser.add_argument(
        "--confirm-write",
        action="store_true",
        help="Explicit second guard for database writes.",
    )
    args = parser.parse_args()

    if args.confirm_write and not args.load:
        parser.error("--confirm-write can only be used together with --load")

    report = validate_datasets(args.data_dir)
    print(json.dumps(report, indent=2, sort_keys=True))
    if not report["valid"]:
        return 1

    if not args.load:
        print("Preflight passed; no database changes were made.")
        return 0

    if not args.confirm_write:
        parser.error("Database loading requires both --load and --confirm-write")

    _load_into_database(args.data_dir, report["row_counts"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
