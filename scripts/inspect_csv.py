import csv
from pathlib import Path
from collections import Counter

data_dir = Path("data/raw")

for filename in ["agents.csv", "costs.csv", "hubs.csv", "order_logs.csv", "orders.csv", "volume_forecast.csv"]:
    path = data_dir / filename
    print(f"\n=== {filename} ===")
    with path.open("r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        rows = list(reader)
    print(f"Columns: {fieldnames}")
    print(f"Row count: {len(rows)}")
    if rows:
        print("Sample row:", rows[0])
