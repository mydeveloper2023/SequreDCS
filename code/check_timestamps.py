"""Audit relative timestamps in archived IEC 104 CSV exports."""

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path


def audit(path):
    raw = path.read_bytes()
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), delimiter=";")
    if "Relative Time" not in (reader.fieldnames or []):
        raise ValueError("Missing Relative Time column")
    timestamps = []
    records = Counter()
    for index, row in enumerate(reader, start=1):
        try:
            timestamp = Decimal(row["Relative Time"] or "")
        except InvalidOperation as error:
            raise ValueError(f"Invalid timestamp at data row {index}") from error
        if not timestamp.is_finite() or timestamp < 0:
            raise ValueError(f"Invalid timestamp at data row {index}")
        if None in row or any(value is None for value in row.values()):
            raise ValueError(f"Invalid CSV width at data row {index}")
        timestamps.append(timestamp)
        records[tuple(row.items())] += 1
    if len(timestamps) < 2:
        raise ValueError("At least two timestamps are required")
    gaps = sorted(later - earlier for earlier, later in zip(timestamps, timestamps[1:]))
    backward = sum(gap < 0 for gap in gaps)
    if backward:
        raise ValueError(f"Found {backward} backward timestamps")
    summary = {
        "sha256": hashlib.sha256(raw).hexdigest(),
        "rows": len(timestamps),
        "equal_adjacent_timestamps": gaps.count(0),
        "elapsed_seconds": str(timestamps[-1] - timestamps[0]),
        "p99_gap_seconds": str(gaps[(99 * len(gaps) + 99) // 100 - 1]),
        "max_gap_seconds": str(gaps[-1]),
    }
    return summary, records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("normal", type=Path)
    parser.add_argument("scenario", type=Path)
    args = parser.parse_args()
    try:
        normal, normal_records = audit(args.normal)
        scenario, scenario_records = audit(args.scenario)
        report = {
            "normal": normal,
            "scenario": scenario,
            "row_overlap": {
                "matched": sum((normal_records & scenario_records).values()),
                "normal_only": sum((normal_records - scenario_records).values()),
                "scenario_only": sum((scenario_records - normal_records).values()),
            },
        }
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Timestamp audit failed: {error}\n")
    print(json.dumps(report, indent=2))
