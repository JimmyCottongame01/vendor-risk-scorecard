"""Join KEV entries to their EPSS scores."""
import pandas as pd



def join_kev_epss(kev, epss):
    return kev.merge(epss, how="left", left_on="cveID", right_on="cve")




if __name__ == "__main__":
    kev = pd.read_parquet("data/interim/kev.parquet")
    epss = pd.read_parquet("data/interim/epss.parquet")
    merged = join_kev_epss(kev, epss)
    missing = merged["epss"].isna().sum()
    print(f"KEV rows: {len(kev)}, after join: {len(merged)}")
    print(f"KEV entries with no EPSS score: {missing}")
    print(merged.loc[merged["epss"].isna(), "cveID"].head(10).to_string(index=False))
    merged.to_parquet("data/interim/kev_epss.parquet", index=False)


