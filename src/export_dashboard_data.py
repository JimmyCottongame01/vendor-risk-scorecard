"""Write the dashboard's data files: a search index, one file per scored vendor, and chart tables."""
import json
from pathlib import Path

import pandas as pd

OUT = Path("docs/data")


def records(df):
    return json.loads(df.to_json(orient="records"))


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, separators=(",", ":")))


def export(metrics, monthly, top):
    write_json(OUT / "index.json", records(metrics[["vendor", "tier", "cves", "kev"]]))
    scored = metrics[metrics["tier"] == "scored"]
    monthly_by = {v: g for v, g in monthly.groupby("vendor")}
    top_by = {v: g for v, g in top.groupby("vendor")}
    for row in records(scored):
        v = row["vendor"]
        payload = {
            "metrics": row,
            "monthly": records(monthly_by[v][["month", "cves", "kev"]]) if v in monthly_by else [],
            "top": records(top_by[v].drop(columns="vendor")),
        }
        write_json(OUT / "vendors" / f"{v}.json", payload)
    return len(scored)


if __name__ == "__main__":
    metrics = pd.read_parquet("data/processed/vendor_metrics.parquet")
    monthly = pd.read_parquet("data/interim/vendor_monthly.parquet")
    top = pd.read_parquet("data/interim/vendor_top_cves.parquet")
    n = export(metrics, monthly, top)
    write_json(OUT / "coverage.json", records(pd.read_csv("data/processed/vendor_data_coverage.csv")))
    write_json(OUT / "volume.json", records(pd.read_csv("data/processed/volume_comparison.csv")))
    print(n, "vendor files;", len(metrics), "vendors in the search index")
