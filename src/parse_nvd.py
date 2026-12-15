"""Parse the raw NVD pages into one clean table: one row per CVE."""
import json
from pathlib import Path


import pandas as pd


SCORE_ORDER = ["cvssMetricV40", "cvssMetricV31", "cvssMetricV30", "cvssMetricV2"]



def pick_score(metrics):
    """Return (version, score, severity) from the best available CVSS entry."""
    metrics = metrics or {}
    for key in SCORE_ORDER:
        entries = metrics.get(key) or []
        if not entries:
            continue
        entries = sorted(entries, key=lambda e: e.get("type") != "Primary")
        data = entries[0].get("cvssData", {})
        severity = data.get("baseSEverity") or entries[0].get("baseSeverity")
        return key, data.get("baseScore"), severity
    return None, None, None



def english(descriptions):
    for d in descriptions or []:
        if d.get("lang") ==  "en":
            return d.get("value")
    return None


def cwes(weaknesses):
    found = []
    for w in weaknesses or []:
        for d in w.get("description", []):
            value = d.get("value")
            if value and value not in found:
                found.append(value)
    return found



def cpe_pairs(configurations):
    found = []
    for cfg in configurations or []:
        for node in cfg.get("nodes", []):
            for m in node.get("cpeMatch", []):
                if not m.get("vulnerable"):
                    continue
                parts = m.get("criteria", "").split(":")
                if len(parts) > 4:
                    pair = parts[3] + ":" + parts[4]
                    if pair not in found:
                        found.append(pair)
    return found



def parse_record(cve):
    version, score, severity = pick_score(cve.get("metrics"))
    return {
        "cve_id": cve.get("id"),
        "published": cve.get("published"),
        "last_modified": cve.get("lastmodified"),
        "status": cve.get("vulnstatus"),
        "description": english(cve.get("descriptions")),
        "cvss_version": version,
        "cvss_score": score,
        "cvss_severity": severity,
        "cwes": cwes(cve.get("weaknesses")),
        "vendor_products": cpe_pairs(cve.get("configurations")),
    }



def parse_all(folder):
    rows = []
    for path in sorted(Path(folder).glob("page_*.json")):
        with open(path) as f:
            data = json.load(f)
        for item in data.get("vulnerabilities", []):
            rows.append(parse_record(item.get("cve", {})))
    return pd.DataFrame(rows)



if __name__  == "__main__":
    df = parse_all("data/raw/nvd")
    df.to_parquet("data/interim/nvd.parquet")
    print("Rows:", len(df))
    print("With a CVSS score:", df["cvss_score"].notna().sum())
    print("With a CWE:", (df["cwes"].str.len() > 0).sum())
    print("With vendor:product:", (df["vendor_products"].str.len() > 0).sum())

