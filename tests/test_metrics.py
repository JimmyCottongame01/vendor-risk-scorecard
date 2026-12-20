import pandas as pd
import pytest

from vendor_metrics import MIN_CVES


@pytest.fixture(scope="module")
def metrics():
    return pd.read_parquet("data/processed/vendor_metrics.parquet")


def test_one_row_per_vendor(metrics):
    assert metrics["vendor"].is_unique


def test_tiers_follow_cutoff(metrics):
    scored = metrics[metrics["tier"] == "scored"]
    limited = metrics[metrics["tier"] == "limited history"]
    assert (scored["cves"] >= MIN_CVES).all()
    assert (limited["cves"] < MIN_CVES).all()
    assert len(scored) + len(limited) == len(metrics)


def test_counts_are_consistent(metrics):
    assert (metrics["kev"] <= metrics["cves"]).all()
    assert (metrics["direct_kev"] <= metrics["kev"]).all()
    assert (metrics["ransomware_kev"] <= metrics["kev"]).all()
    assert (metrics["kev_since_launch"] <= metrics["kev"]).all()


def test_shares_between_zero_and_one(metrics):
    assert metrics["exploited_share"].between(0, 1).all()
    assert metrics["high_crit_share"].dropna().between(0, 1).all()


def test_kev_total_matches_vendor_cve_table(metrics):
    table = pd.read_parquet("data/processed/vendor_cves.parquet")
    assert metrics["kev"].sum() == table["in_kev"].sum()


def test_days_to_kev_only_when_post_launch_kev_exists(metrics):
    none = metrics[metrics["kev_since_launch"] == 0]
    assert none["median_days_to_kev"].isna().all()


def test_percentiles_only_for_scored_vendors():
    import pandas as pd
    m = pd.read_parquet("data/processed/vendor_metrics.parquet")
    scored = m["tier"] == "scored"
    for col in["exploited_share_pct", "high_crit_share_pct", "median_days_to_kev_pct"]:
        assert m.loc[~scored, col].isna().all()
        assert m[col].dropna().between(0, 100).all()
    assert m.loc[scored, "exploited_share_pct"].notna().all()
