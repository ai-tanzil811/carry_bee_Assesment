from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, Iterator
import os
import json
import urllib.request
import urllib.error
import ssl

from scripts.data_contract import SCHEMA_NAME, TABLE_SPECS, IMPORT_ORDER, TableSpec
from scripts.data_validation import _typed_source_rows

SUPABASE_URL_VARIABLE = "SUPABASE_URL"
SUPABASE_KEY_VARIABLE = "SUPABASE_SERVICE_ROLE_KEY"
BATCH_SIZE = 500


def _json_safe_value(value: Any) -> Any:
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    return value


def _row_dicts(source_path: Path, spec: TableSpec) -> Iterator[Dict[str, Any]]:
    for values in _typed_source_rows(source_path, spec):
        yield {
            column: _json_safe_value(value)
            for column, value in zip(spec.columns, values)
        }


def _make_request(url: str, method: str, headers: Dict[str, str], data: Any = None, context: ssl.SSLContext = None) -> Dict[str, Any]:
    """Make HTTP request to Supabase REST API."""
    if data is not None:
        data = json.dumps(data).encode('utf-8')

    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, context=context) as response:
            if response.status == 204:
                return {}
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8')
        raise RuntimeError(f"HTTP {e.code}: {error_body}")


def _get_content_range_count(url: str, headers: Dict[str, str], context: ssl.SSLContext) -> int:
    """Get row count from Supabase REST API Content-Range header."""
    req = urllib.request.Request(url, method="GET", headers=headers)
    with urllib.request.urlopen(req, context=context) as response:
        content_range = response.headers.get('Content-Range', '')
        if content_range and '/' in content_range:
            return int(content_range.split('/')[-1])
        return 0


def _load_into_database(data_dir: Path, expected_rows: Dict[str, int]) -> None:
    supabase_url = os.environ.get(SUPABASE_URL_VARIABLE)
    supabase_key = os.environ.get(SUPABASE_KEY_VARIABLE)
    if not supabase_url or not supabase_key:
        raise SystemExit(
            "{} and {} must both be set; no database connection was attempted.".format(
                SUPABASE_URL_VARIABLE, SUPABASE_KEY_VARIABLE
            )
        )

    # Supabase REST API base URL
    rest_url = f"{supabase_url.rstrip('/')}/rest/v1"
    headers = {
        "apikey": supabase_key,
        "Authorization": f"Bearer {supabase_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Prefer": "count=exact",
    }

    # Create SSL context that skips certificate verification (for local dev on Windows)
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE

    # 1. Verify tables exist and are completely empty
    print("Checking existing table row counts...")
    for table_name in IMPORT_ORDER:
        count_url = f"{rest_url}/{table_name}?select=id&limit=0"
        total = _get_content_range_count(count_url, headers, ssl_context)

        if total != 0:
            raise RuntimeError(
                "Refusing to append or overwrite: {}.{} has {} row(s). "
                "All target tables must be empty.".format(
                    SCHEMA_NAME, table_name, total
                )
            )
        print(f"  {SCHEMA_NAME}.{table_name}: {total} rows (empty - OK)")

    # 2. Insert in batches in IMPORT_ORDER
    for table_name in IMPORT_ORDER:
        spec = TABLE_SPECS[table_name]
        source_path = data_dir / spec.filename
        batch = []
        inserted = 0
        for row_dict in _row_dicts(source_path, spec):
            batch.append(row_dict)
            if len(batch) >= BATCH_SIZE:
                url = f"{rest_url}/{table_name}"
                _make_request(url, "POST", headers, batch, ssl_context)
                inserted += len(batch)
                print(f"  Inserted batch of {len(batch)} rows into {table_name} (total: {inserted})")
                batch.clear()
        if batch:
            url = f"{rest_url}/{table_name}"
            _make_request(url, "POST", headers, batch, ssl_context)
            inserted += len(batch)
            print(f"  Inserted final batch of {len(batch)} rows into {table_name} (total: {inserted})")

    # 3. Verify final row counts
    print("Verifying final row counts...")
    for table_name in IMPORT_ORDER:
        count_url = f"{rest_url}/{table_name}?select=id&limit=0"
        loaded_rows = _get_content_range_count(count_url, headers, ssl_context)
        expected_count = expected_rows[TABLE_SPECS[table_name].filename]
        if loaded_rows != expected_count:
            raise RuntimeError(
                "Row-count mismatch for {}.{}: expected {}, found {}.".format(
                    SCHEMA_NAME, table_name, expected_count, loaded_rows
                )
            )
        print(f"  {SCHEMA_NAME}.{table_name}: {loaded_rows} rows (expected {expected_count})")

    print("Import committed. Verified row counts:")
    for table_name in IMPORT_ORDER:
        filename = TABLE_SPECS[table_name].filename
        print("  {}.{}: {}".format(SCHEMA_NAME, table_name, expected_rows[filename]))


def _expected_rows(data_dir: Path) -> Dict[str, int]:
    """Calculate expected row counts from CSV files (excluding headers)."""
    counts = {}
    for spec in TABLE_SPECS.values():
        source_path = data_dir / spec.filename
        with open(source_path, 'r', encoding='utf-8') as f:
            # Count lines minus header
            count = sum(1 for _ in f) - 1
            counts[spec.filename] = max(0, count)
    return counts


if __name__ == "__main__":
    import sys
    project_root = Path(__file__).resolve().parent.parent
    data_dir = project_root / "data" / "raw"
    if not data_dir.exists():
        print(f"Data directory not found: {data_dir}")
        sys.exit(1)
    expected = _expected_rows(data_dir)
    _load_into_database(data_dir, expected)