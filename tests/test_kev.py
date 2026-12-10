from pathlib import Path

import pandas as pd
import pytest

from ingest_kev import load_kev

RAW = sorted(Path("data/raw").glob("kev_*.json"))


@pytest.fixture(scope="module")
def kev():
    if not RAW:
        pytest.skip("no raw KEV file in data/raw")
    return load_kev(RAW[-1])


def test_row_count_matches_feed(kev):
    df, claimed = kev
    assert len(df) == claimed


def test_cve_ids_unique(kev):
    df, _ = kev
    assert df["cveID"].is_unique


def test_expected_columns_present(kev):
    df, _ = kev
    needed = {"cveID", "vendorProject", "product", "dateAdded", "knownRansomwareCampaignUse"}
    assert needed <= set(df.columns)


def test_dates_parse(kev):
    df, _ = kev
    pd.to_datetime(df["dateAdded"], errors="raise")
