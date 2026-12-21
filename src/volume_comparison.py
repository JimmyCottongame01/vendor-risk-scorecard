"""Compare Microsoft's own Patch Tuesday CVE counts with NVD's all-vendor monthly counts."""
import pandas as pd


def volume_comparison():
    n = pd.read_parquet("data/interim/nvd.parquet", columns=["cve_id", "published"])
    n["month"] = pd.to_datetime(n["published"], utc=True).dt.strftime("%Y-%m")
    nvd_all = n.groupby("month").size().rename("nvd_all")
    pt = pd.read_csv("data/processed/patch_tuesday_monthly.csv").set_index("month")
    t = pd.concat([nvd_all, pt["own"], pt["azure_linux"]], axis=1).loc["2016-01":"2026-12"]
    base = t.loc["2025-01":"2025-12"].mean()
    x = (t / base).round(2).add_suffix("_x")
    return t.join(x)


if __name__ == "__main__":
    t = volume_comparison()
    t.to_csv("data/processed/volume_comparison.csv")
    print(len(t), "months")
    print(t.loc["2026-06":].to_string())
