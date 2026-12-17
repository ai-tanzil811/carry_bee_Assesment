from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, Iterator
import os
import json
import urllib.request
import urllib.error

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


def _make_request(url: str, method: str, headers: Dict[str, str], data: Any = None) -> Dict[str, Any]:
    """Make HTTP request to Supabase REST API."""
    if data is not None:
        data = json.dumps(data).encode('utf-8')

    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req) as response:
            if response.status == 204:
                return {}
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8')
        raise RuntimeError(f"HTTP {e.code}: {error_body}")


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

    # 1. Verify tables exist and are completely empty
    for table_name in IMPORT_ORDER:
        url = f"{rest_url}/{table_name}?select=count&limit=0"
        req_headers = headers.copy()
        req_headers["Accept"] = "application/json"
        response = _make_request(url, "HEAD", req_headers)
        # Get count from Content-Range header
        # Actually we need to use GET for count
        count_url = f"{rest_url}/{table_name}?select=id&limit=0"
        count_response = _make_request(count_url, "GET", headers)
        # The response should have a range header or we need to check differently
        # Let's use a simpler approach - just try to insert and catch duplicates
        # Actually Supabase REST returns count in header when Prefer: count=exact
        pass

    # Use GET with count
    for table_name in IMPORT_ORDER:
        count_url = f"{rest_url}/{table_name}?select=id&limit=0"
        req = urllib.request.Request(count_url, method="GET", headers=headers)
        with urllib.request.urlopen(req) as response:
            content_range = response.headers.get('Content-Range', '')
            if content_range:
                # Format: "0-0/0" or similar
                total = int(content_range.split('/')[-1]) if '/' in content_range else 0
            else:
                total = 0

            if total != 0:
                raise RuntimeError(
                    "Refusing to append or overwrite: {}.{} has {} row(s). "
                    "All target tables must be empty.".format(
                        SCHEMA_NAME, table_name, total
                    )
                )

    # 2. Insert in batches in IMPORT_ORDER
    for table_name in IMPORT_ORDER:
        spec = TABLE_SPECS[table_name]
        source_path = data_dir / spec.filename
        batch = []
        for row_dict in _row_dicts(source_path, spec):
            batch.append(row_dict)
            if len(batch) >= BATCH_SIZE:
                url = f"{rest_url}/{table_name}"
                _make_request(url, "POST", headers, batch)
                batch.clear()
        if batch:
            url = f"{rest_url}/{table_name}"
            _make_request(url, "POST", headers, batch)

    # 3. Verify final row counts
    for table_name in IMPORT_ORDER:
        count_url = f"{rest_url}/{table_name}?select=id&limit=0"
        req = urllib.request.Request(count_url, method="GET", headers=headers)
        with urllib.request.urlopen(req) as response:
            content_range = response.headers.get('Content-Range', '')
            if content_range:
                loaded_rows = int(content_range.split('/')[-1]) if '/' in content_range else 0
            else:
                loaded_rows = 0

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