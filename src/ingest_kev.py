"""Load the raw CISA KEV JSON and save it as a table."""
import json
import sys
from pathlib import Path

import pandas as pd



def load_kev(path):
    with open(path) as f:
        data = json.load(f)
    df = pd.DataFrame(data["vulnerabilities"])
    return df, data["count"]


if __name__=="__main__":
    raw_path = Path(sys.argv[1])
    df, claimed = load_kev(raw_path)
    out = Path("data/interim/kev.parquet")
    df.to_parquet(out, index=False)
    print(f"Rows: {len(df)} (feed says {claimed})")
    print("Columns:", list(df.columns))
