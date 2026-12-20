"""Build one row per (CVE, vendor) pair, with exploitation flags from KEV."""
import pandas as pd


from vendors import canonical_vendor, load_aliases, vendors_of



def build_vendor_cves(nvd, kev, aliases):
    """Return (table, unattributed): one row per CVE and vendor."""
    nvd = nvd.copy()
    nvd["vendor"] = nvd["vendor_products"].map(lambda x: vendors_of(x, aliases))
    unattributed = int((nvd["vendor"].map(len) == 0).sum())
    keep = ["cve_id", "vendor", "published", "cvss_score", "cvss_severity"]
    table = nvd[keep].explode("vendor").dropna(subset=["vendor"])
    owners = kev["vendorProject"].map(lambda x: canonical_vendor(x, aliases))
    kev = kev.assign(kev_owner=owners)
    flags = kev[["cveID", "dateAdded", "knownRansomwareCampaignUse", "kev_owner"]].rename(
        columns={
            "cveID": "cve_id",
            "dateAdded": "kev_date_added",
            "knownRansomwareCampaignUse": "ransomware",
        }
    )
    table = table.merge(flags, on="cve_id", how="left")
    table["in_kev"] = table["kev_date_added"].notna()
    table["direct"] = table["in_kev"] & (table["vendor"] == table["kev_owner"])
    return table, unattributed



if __name__ == "__main__":
    nvd = pd.read_parquet("data/interim/nvd.parquet")
    kev = pd.read_parquet("data/interim/kev.parquet")
    table, unattributed = build_vendor_cves(nvd, kev, load_aliases())
    table.to_parquet("data/processed/vendor_cves.parquet")
    print("Rows:", len(table))
    print("Vendors:", table["vendor"].nunique())
    print("CVEs with no vendor:", unattributed)
    print("KEV rows:", table["in_kev"].sum())
