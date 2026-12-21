import pandas as pd
import pytest


@pytest.fixture(scope="module")
def top():
    return pd.read_parquet("data/interim/vendor_top_cves.parquet")


def test_at_most_ten_per_vendor(top):
    assert top.groupby("vendor").size().max() <= 10


def test_every_scored_vendor_present(top):
    m = pd.read_parquet("data/processed/vendor_metrics.parquet")
    scored = set(m.loc[m["tier"] == "scored", "vendor"])
    assert set(top["vendor"]) == scored


def test_no_repeated_cve_per_vendor(top):
    assert not top.duplicated(["vendor", "cve_id"]).any()


def test_exploited_come_first(top):
    for _, g in top.groupby("vendor"):
        assert (g["in_kev"].astype(int).diff().fillna(0) <= 0).all()


def test_microsoft_first_row_matches_hand_check(top):
    first = top[top["vendor"] == "microsoft"].iloc[0]
    assert first["cve_id"] == "CVE-2020-1350"


def test_descriptions_are_cut_short(top):
    assert top["description"].dropna().str.len().max() <= 240
