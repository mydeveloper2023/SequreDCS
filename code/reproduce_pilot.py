"""Generate the IEC 104 pilot reports and LaTeX table in a new directory."""

import argparse
import json
from pathlib import Path
from urllib.request import urlopen

from check_dataset import SIZE, SOURCE
from export_pilot_table import render
from normal_baseline import evaluate
from run_pilot import run


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path, help="New directory for the three outputs")
    parser.add_argument("--file", type=Path, help="Local copy of the pinned normal CSV")
    args = parser.parse_args()
    with (args.file.open("rb") if args.file else urlopen(SOURCE, timeout=30)) as stream:
        raw = stream.read(SIZE + 1)

    baseline = evaluate(raw)
    pilot = run(raw)
    table = render(baseline, pilot)
    args.output_dir.mkdir(parents=True)
    for name, report in (("normal-baseline", baseline), ("isolation-forest-pilot", pilot)):
        (args.output_dir / f"{name}.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8"
        )
    (args.output_dir / "pilot-alerts.tex").write_text(table, encoding="utf-8")
