"""Print a data-only inventory of the supplied assessment CSV files."""

import argparse
import json
from pathlib import Path

from scripts.data_validation import inspect_datasets


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "data" / "raw",
        help="Directory containing the unmodified source CSV files.",
    )
    args = parser.parse_args()
    print(json.dumps(inspect_datasets(args.data_dir), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
