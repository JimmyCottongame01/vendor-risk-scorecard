import pandas as pd
import pytest


@pytest.fixture(scope="module")
def monthly():
    return pd.read_parquet("data/interim/vendor_monthly.parquet")


@pytest.fixture(scope="module")
def coverage():
    return pd.read_csv("data/processed/vendor_data_coverage.csv")


def test_kev_never_exceeds_cves(monthly):
    assert (monthly["kev"] <= monthly["cves"]).all()


def test_one_row_per_vendor_month(monthly):
    assert not monthly.duplicated(["vendor", "month"]).any()


def test_only_scored_vendors(monthly):
    m = pd.read_parquet("data/processed/vendor_metrics.parquet")
    scored = set(m.loc[m["tier"] == "scored", "vendor"])
    assert set(monthly["vendor"]) <= scored


def test_microsoft_october_2026_matches_hand_check(monthly):
    row = monthly[(monthly["vendor"] == "microsoft") & (monthly["month"] == "2026-10")].iloc[0]
    assert row["cves"] == 1426


def test_coverage_covers_all_months(coverage):
    assert len(coverage) == 132
    assert coverage["share"].between(0, 1).all()


def test_incomplete_flags(coverage):
    flagged = set(coverage.loc[coverage["incomplete"], "month"])
    assert "2026-12" in flagged
    assert not any(m.startswith("2025") for m in flagged)
