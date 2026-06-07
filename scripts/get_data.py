"""Download the Walmart retail sales dataset from Kaggle into ./data.

Dataset: aslanahmedov/walmart-sales-forecast
    https://www.kaggle.com/datasets/aslanahmedov/walmart-sales-forecast

Prerequisites
-------------
- A Kaggle API token at ~/.kaggle/kaggle.json (see https://www.kaggle.com/docs/api).
- The `kaggle` package installed (see requirements.txt).

Usage
-----
    python scripts/get_data.py

The raw CSVs are written to ./data which is git-ignored.
"""
from __future__ import annotations

import sys
from pathlib import Path

DATASET_SLUG = "aslanahmedov/walmart-sales-forecast"
DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    try:
        # Import is deferred so a missing/invalid token raises a clear message.
        from kaggle.api.kaggle_api_extended import KaggleApi
    except Exception as exc:  # pragma: no cover - environment dependent
        print(f"Could not import the kaggle package: {exc}", file=sys.stderr)
        print("Install it with: pip install kaggle", file=sys.stderr)
        return 1

    api = KaggleApi()
    api.authenticate()

    print(f"Downloading {DATASET_SLUG} -> {DATA_DIR} ...")
    api.dataset_download_files(DATASET_SLUG, path=str(DATA_DIR), unzip=True)

    csvs = sorted(p.name for p in DATA_DIR.glob("*.csv"))
    if not csvs:
        print("Download finished but no CSV files were found.", file=sys.stderr)
        return 1

    print("Done. Files in data/:")
    for name in csvs:
        print(f"  - {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
