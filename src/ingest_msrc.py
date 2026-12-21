"""Download MSRC monthly security update documents and count CVEs per month."""
import json
import time
import urllib.request
import re
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw/msrc")
UPDATES_PATH = RAW_DIR / "updates.json"
TITLE_PATTERN = re.compile(r"^[A-Za-z]+ \d{4} Security Updates$")


def regular_months(path=UPDATES_PATH):
    """One row per regular monthly document; extras like Early and Mariner are skipped."""
    with open(path) as f:
        entries = json.load(f)["value"]
    rows = []
    for e in entries:
        if TITLE_PATTERN.match(e["DocumentTitle"] or ""):
            rows.append({
                "id": e["ID"],
                "month": e["InitialReleaseDate"][:7],
                "url": e["CvrfUrl"],
            })
    return pd.DataFrame(rows).sort_values("month").reset_index(drop=True)


def cve_groups(doc):
    """One row per record: its ID and group (own, azure_linux, advisory, no_products)."""
    if "Vulnerability" not in doc:
        return pd.DataFrame(columns=["cve", "group"])
    name = {p["ProductID"]: p["Value"] for p in doc["ProductTree"]["FullProductName"]}
    rows = []
    for r in doc["Vulnerability"]:
        # two known status entries (2022-Jun, 2023-Mar) have no product list; skip only those
        names = {name[i] for s in r["ProductStatuses"] if "ProductID" in s for i in s["ProductID"]}
        if not r["CVE"].startswith("CVE-"):
            group = "advisory"
        elif not names:
            group = "no_products"
        elif all(("Azure Linux" in n) or ("Mariner" in n) for n in names):
            group = "azure_linux"
        else:
            group = "own"
        rows.append({"cve": r["CVE"], "group": group})
    return pd.DataFrame(rows)



def download_month(row, pause=1.0):
    """Save one monthly document unless it is already on disk. Returns its path."""
    path = RAW_DIR / f"{row['id']}.json"
    if path.exists():
        return path
    req = urllib.request.Request(row["url"], headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        tmp = path.with_suffix(".part")
        tmp.write_bytes(resp.read())
    tmp.rename(path)
    time.sleep(pause)
    return path



def build_tables(months):
    """Return (rows, monthly): one row per record per month, and counts per month by group."""
    parts = []
    for _, row in months.iterrows():
        with open(RAW_DIR / f"{row['id']}.json") as f:
            doc = json.load(f)
        g = cve_groups(doc)
        g["month"] = row["month"]
        parts.append(g)
    rows = pd.concat(parts, ignore_index=True)
    dupes = rows.duplicated().sum()
    rows = rows.drop_duplicates().reset_index(drop=True)
    print("exact duplicate rows removed:", dupes)
    monthly = rows.groupby(["month", "group"]).size().unstack(fill_value=0)
    monthly = monthly.reindex(
        index=months["month"],
        columns=["own", "azure_linux", "advisory", "no_products"],
        fill_value=0,
    )
    monthly["total"] = monthly.sum(axis=1)
    return rows, monthly



if __name__ == "__main__":
    months = regular_months()
    rows, monthly = build_tables(months)
    rows.to_parquet("data/interim/msrc_cves.parquet", index=False)
    monthly.reset_index().to_csv("data/processed/patch_tuesday_monthly.csv", index=False)
    print(len(rows), "rows;", len(monthly), "months")
    print(monthly[monthly.index.str.endswith("-12")].to_string())
