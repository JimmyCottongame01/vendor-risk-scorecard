"""Load the raw EPSS CSV (gzip) and save it as a table."""
import gzip
import sys
from pathlib import Path

import pandas as pd


def load_epss(path):
    with gzip.open(path, "rt") as f:
        meta = f.readline().strip()
    df = pd.read_csv(path, comment="#")
    return df, meta


if __name__ == "__main__":
    raw_path = Path(sys.argv[1])
    df, meta = load_epss(raw_path)
    out = Path("data/interim/epss.parquet")
    df.to_parquet(out, index=False)
    print(f"Rows: {len(df)}")
    print("Meta:", meta)
    print("Columns:", list(df.columns))
