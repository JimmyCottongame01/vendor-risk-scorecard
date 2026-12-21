"""Top CVEs per scored vendor: exploited first, then CVSS score, then newest."""
import pandas as pd

TOP_N = 10


def top_cves(vendor_cves, nvd, metrics, n=TOP_N):
    scored = set(metrics.loc[metrics["tier"] == "scored", "vendor"])
    t = vendor_cves[vendor_cves["vendor"].isin(scored)].copy()
    t = t.sort_values(
        ["vendor", "in_kev", "cvss_score", "published"],
        ascending=[True, False, False, False],
        na_position="last",
    )
    top = t.groupby("vendor").head(n)
    top = top.merge(nvd[["cve_id", "description"]], on="cve_id", how="left")
    top["description"] = top["description"].str.slice(0, 240)
    cols = ["vendor", "cve_id", "published", "cvss_score", "cvss_severity", "in_kev", "description"]
    return top[cols]


if __name__ == "__main__":
    vc = pd.read_parquet("data/processed/vendor_cves.parquet")
    nvd = pd.read_parquet("data/interim/nvd.parquet", columns=["cve_id", "description"])
    m = pd.read_parquet("data/processed/vendor_metrics.parquet")
    out = top_cves(vc, nvd, m)
    out.to_parquet("data/interim/vendor_top_cves.parquet", index=False)
    print(len(out), "rows;", out["vendor"].nunique(), "vendors")
    ms = out[out["vendor"] == "microsoft"]
    print(ms[["cve_id", "published", "cvss_score", "in_kev"]].to_string(index=False))
