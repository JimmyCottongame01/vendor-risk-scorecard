"""Per-vendor monthly CVE and KEV counts for the dashboard trend chart."""
import pandas as pd

START = "2016-01"
THRESHOLD = 0.45


def vendor_monthly(vendor_cves, metrics):
    scored = set(metrics.loc[metrics["tier"] == "scored", "vendor"])
    t = vendor_cves[vendor_cves["vendor"].isin(scored)].copy()
    t["month"] = t["published"].str[:7]
    t = t[t["month"] >= START]
    g = t.groupby(["vendor", "month"]).agg(
        cves=("cve_id", "nunique"), kev=("in_kev", "sum")
    )
    g["kev"] = g["kev"].astype(int)
    return g.reset_index()

def month_coverage(nvd, vendor_cves):
    n = nvd[["cve_id", "published"]].copy()
    n["month"] = n["published"].str[:7]
    n["has_vendor"] = n["cve_id"].isin(set(vendor_cves["cve_id"]))
    g = n.groupby("month").agg(
        nvd_cves=("cve_id", "nunique"), with_vendor=("has_vendor", "sum")
    )
    g["share"] = (g["with_vendor"] / g["nvd_cves"]).round(3)
    g["incomplete"] = g["share"] < THRESHOLD
    return g.loc[START:].reset_index()


if __name__ == "__main__":
    vc = pd.read_parquet("data/processed/vendor_cves.parquet")
    m = pd.read_parquet("data/processed/vendor_metrics.parquet")
    nvd = pd.read_parquet("data/interim/nvd.parquet", columns=["cve_id", "published"])
    out = vendor_monthly(vc, m)
    out.to_parquet("data/interim/vendor_monthly.parquet", index=False)
    print(len(out), "rows;", out["vendor"].nunique(), "vendors")
    cov = month_coverage(nvd, vc)
    cov.to_csv("data/processed/vendor_data_coverage.csv", index=False)
    print(len(cov), "months;", cov["incomplete"].sum(), "flagged incomplete")
    print(cov.loc[cov["incomplete"], "month"].tolist())
