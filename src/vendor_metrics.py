"""Compute per-vendor metrics from the CVE-vendor table."""
import pandas as pd


MIN_CVES = 20
LAUNCH = pd.Timestamp("2021-11-03", tz="UTC")


def vendor_metrics(table):
    """Return one row per vendor with counts, rates and a reporting tier."""
    t = table.copy()
    published = pd.to_datetime(t["published"], errors="coerce", utc=True).dt.normalize()
    added = pd.to_datetime(t["kev_date_added"], errors="coerce", utc=True).dt.normalize()
    days = (added - published).dt.days
    t["days_to_kev"] = days.where(published >= LAUNCH)
    t["high_crit"] = t["cvss_severity"].isin(["HIGH", "CRITICAL"])
    t["has_score"] = t["cvss_score"].notna()
    t["ransom"] = t["in_kev"] & (t["ransomware"] == "Known")
    t["kev_since_launch"] = t["in_kev"] & (published >= LAUNCH)
    g = t.groupby("vendor").agg(
        cves=("cve_id", "nunique"),
        kev=("in_kev", "sum"),
        direct_kev=("direct", "sum"),
        ransomware_kev=("ransom", "sum"),
        scored_cves=("has_score", "sum"),
        high_crit=("high_crit", "sum"),
        kev_since_launch=("kev_since_launch", "sum"),
        median_days_to_kev=("days_to_kev", "median"),
    )
    g["exploited_share"] = g["kev"] / g["cves"]
    g["high_crit_share"] = g["high_crit"] / g["scored_cves"]
    g["tier"] = "limited history"
    g.loc[g["cves"] >= MIN_CVES, "tier"] = "scored"
    scored = g["tier"] == "scored"
    for col in ["exploited_share", "high_crit_share", "median_days_to_kev"]:
        g[col + "_pct"] = g.loc[scored, col].rank(pct=True) * 100
    return g.reset_index()



if __name__ == "__main__":
    table = pd.read_parquet("data/processed/vendor_cves.parquet")
    metrics = vendor_metrics(table)
    metrics.to_parquet("data/processed/vendor_metrics.parquet")
    print(metrics["tier"].value_counts())
