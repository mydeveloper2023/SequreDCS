"""Train an offline IEC 104 anomaly detector on one normal capture."""

import argparse
import json
from math import ceil
from pathlib import Path
from urllib.request import urlopen

import sklearn
from sklearn.ensemble import IsolationForest

from check_dataset import SIZE, SOURCE, inspect
from normal_baseline import QUANTILE, WINDOW_ROWS, summarize_windows


def run(raw):
    metadata = inspect(raw)
    windows = summarize_windows(raw)
    train_end = len(windows) * 6 // 10
    calibration_end = len(windows) * 8 // 10
    model = IsolationForest(n_estimators=64, random_state=42, n_jobs=1)
    model.fit(windows[:train_end])
    calibration = sorted(-model.score_samples(windows[train_end:calibration_end]))
    threshold = float(calibration[ceil(QUANTILE * len(calibration)) - 1])
    test = -model.score_samples(windows[calibration_end:])
    alerts = int((test > threshold).sum())
    return {
        "scope": "one normal capture; exploratory held-out window alert rate",
        "dataset_sha256": metadata["sha256"],
        "features": ["mean_ip_length", "asdu_presence_fraction"],
        "window_rows": WINDOW_ROWS,
        "split": "contiguous windows 60/20/20 by file order",
        "training_windows": train_end,
        "calibration_windows": len(calibration),
        "test_windows": len(test),
        "model": "IsolationForest",
        "estimators": 64,
        "random_state": 42,
        "scikit_learn": sklearn.__version__,
        "calibration_quantile": QUANTILE,
        "threshold": threshold,
        "alerts": alerts,
        "alert_rate": alerts / len(test),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    with (args.file.open("rb") if args.file else urlopen(SOURCE, timeout=30)) as stream:
        report = json.dumps(run(stream.read(SIZE + 1)), indent=2) + "\n"
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    print(report, end="")
