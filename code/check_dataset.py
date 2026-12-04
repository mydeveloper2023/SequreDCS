"""Verify the pinned, normal-traffic CSV used for the IEC 104 input check."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen


SOURCE = (
    "https://raw.githubusercontent.com/bodapatisaikrishna/"
    "Resilient-Cybersecurity-in-Smart-Grid-ICS-Communication/"
    "725110c90b3be28e738938ab37b4c2a31edbf187/normal-traffic.csv"
)
SIZE = 5_964_788
SHA256 = "50dc3a76a7d58eae3ae5c9f12d81674dbffc8dcdba66b2ec208074cde819dd45"


def inspect(raw):
    digest = hashlib.sha256(raw).hexdigest()
    if len(raw) != SIZE or digest != SHA256:
        raise ValueError("File does not match the pinned size and SHA-256")

    text = io.StringIO(raw.decode("utf-8-sig"), newline="")
    records = csv.reader(text, delimiter=";", strict=True)
    header = next(records)
    if len(header) != 16 or not {"TimeStamp", "Relative Time", "asduType"} <= set(header):
        raise ValueError("Unexpected CSV header")

    rows = 0
    for rows, record in enumerate(records, start=1):
        if len(record) != len(header):
            raise ValueError(f"Unexpected width at data row {rows}")
    if rows != 58_930:
        raise ValueError(f"Unexpected row count: {rows}")
    return {"bytes": len(raw), "sha256": digest, "rows": rows, "columns": len(header)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, help="Use a local copy of the pinned CSV")
    args = parser.parse_args()
    try:
        if args.file:
            with args.file.open("rb") as stream:
                raw = stream.read(SIZE + 1)
        else:
            with urlopen(SOURCE, timeout=30) as stream:
                raw = stream.read(SIZE + 1)
        report = inspect(raw)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Dataset verification failed: {error}\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
