"""Measure held-out alert rates on the verified IEC 104 normal trace."""

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
from statistics import median

from check_dataset import inspect


WINDOW_ROWS = 100
QUANTILE = 0.99


def summarize_windows(raw):
    trace = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter=";")
    windows = []
    total_length = 0
    asdu_count = 0
    for number, row in enumerate(trace, start=1):
        total_length += int(row["ipLen"])
        asdu_count += bool(row["asduType"].strip())
        if number % WINDOW_ROWS == 0:
            windows.append((total_length / WINDOW_ROWS, asdu_count / WINDOW_ROWS))
            total_length = asdu_count = 0

    return windows


def evaluate(raw, scenario=None):
    verified = inspect(raw)
    windows = summarize_windows(raw)
    scenario_windows = summarize_windows(scenario) if scenario is not None else []
    if scenario is not None and not scenario_windows:
        raise ValueError("Scenario must contain at least one complete window")

    train_end = len(windows) * 6 // 10
    calibration_end = len(windows) * 8 // 10
    train = windows[:train_end]
    calibration = windows[train_end:calibration_end]
    test = windows[calibration_end:]
    center = tuple(map(median, zip(*train)))
    # Normalize lengths to the same units as proportions without fitting on held-out data.
    scales = (max(center[0], 1), 1)

    def scores(rows, width):
        return [
            max(abs(row[i] - center[i]) / scales[i] for i in range(width))
            for row in rows
        ]

    models = {}
    for name, width in (("length", 1), ("length_and_asdu_presence", 2)):
        calibration_scores = sorted(scores(calibration, width))
        rank = math.ceil(QUANTILE * len(calibration_scores))
        threshold = calibration_scores[rank - 1]
        alerts = sum(score > threshold for score in scores(test, width))
        models[name] = {"threshold": threshold, "alerts": alerts, "alert_rate": alerts / len(test)}

        if scenario_windows:
            scenario_alerts = sum(score > threshold for score in scores(scenario_windows, width))
            models[name]["scenario_alerts"] = scenario_alerts
            models[name]["scenario_alert_rate"] = scenario_alerts / len(scenario_windows)

    # Summarize distribution shifts without using test windows to fit thresholds.
    distributions = {}
    for name, partition in (("train", train), ("calibration", calibration), ("test", test)):
        lengths, asdu_shares = zip(*partition)
        distributions[name] = {
            "mean_packet_length_bytes": {
                "min": min(lengths), "median": median(lengths), "max": max(lengths)
            },
            "asdu_presence_fraction": {
                "min": min(asdu_shares), "median": median(asdu_shares), "max": max(asdu_shares)
            },
        }

    report = {
        "feature_distributions": distributions,
        "dataset_sha256": verified["sha256"],
        "window_rows": WINDOW_ROWS,
        "unused_tail_rows": verified["rows"] % WINDOW_ROWS,
        "training_windows": len(train),
        "calibration_windows": len(calibration),
        "test_windows": len(test),
        "calibration_quantile": QUANTILE,
        "models": models,
    }

    if scenario is not None:
        report["scenario"] = {
            "sha256": hashlib.sha256(scenario).hexdigest(),
            "windows": len(scenario_windows),
        }
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--scenario", type=Path, help="Optional CSV assessed with unchanged thresholds")
    args = parser.parse_args()
    scenario = args.scenario.read_bytes() if args.scenario else None
    print(json.dumps(evaluate(args.file.read_bytes(), scenario), indent=2))
