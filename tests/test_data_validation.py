"""Tests for source data validation behavior."""

import unittest
from pathlib import Path

from scripts.data_contract import TABLE_SPECS
from scripts.ingest_data import _typed_source_rows
from scripts.data_validation import (
    duplicate_key_groups,
    forecast_matrix_gap_count,
    orphan_row_count,
    validate_datasets,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


class DataValidationTests(unittest.TestCase):
    def test_supplied_sources_pass_the_integrity_contract(self) -> None:
        report = validate_datasets(REPOSITORY_ROOT / "data" / "raw")

        self.assertTrue(report["valid"], report["issues"])
        self.assertEqual(report["issues"], [])

    def test_duplicate_key_groups_count_repeated_keys_once(self) -> None:
        rows = [
            {"event_id": "e1"},
            {"event_id": "e2"},
            {"event_id": "e1"},
            {"event_id": "e1"},
        ]

        self.assertEqual(duplicate_key_groups(rows, ("event_id",)), 1)

    def test_orphan_check_counts_unmatched_rows(self) -> None:
        rows = [{"hub_id": "H01"}, {"hub_id": "missing"}, {"hub_id": "H02"}]

        self.assertEqual(orphan_row_count(rows, "hub_id", ("H01", "H02")), 1)

    def test_forecast_validation_detects_missing_hub_week_pair(self) -> None:
        weeks = (("2026-10-27", "2026-11-02"), ("2026-11-03", "2026-11-09"))
        rows = [
            {"hub_id": "H01", "week_start": weeks[0][0], "week_end": weeks[0][1]},
            {"hub_id": "H01", "week_start": weeks[1][0], "week_end": weeks[1][1]},
            {"hub_id": "H02", "week_start": weeks[0][0], "week_end": weeks[0][1]},
        ]

        self.assertEqual(forecast_matrix_gap_count(rows, ("H01", "H02"), weeks), 1)

    def test_ingest_adapter_maps_blank_hold_reasons_to_null(self) -> None:
        spec = TABLE_SPECS["order_logs"]
        rows = _typed_source_rows(
            REPOSITORY_ROOT / "data" / "raw" / spec.filename, spec
        )
        status_index = spec.columns.index("status")
        reason_index = spec.columns.index("hold_reason")
        invalid_rows = 0
        row_count = 0

        for row in rows:
            row_count += 1
            if row[status_index] == "Hold":
                invalid_rows += row[reason_index] is None
            else:
                invalid_rows += row[reason_index] is not None

        expected_count = validate_datasets(REPOSITORY_ROOT / "data" / "raw")[
            "row_counts"
        ][spec.filename]
        self.assertEqual(row_count, expected_count)
        self.assertEqual(invalid_rows, 0)


if __name__ == "__main__":
    unittest.main()
