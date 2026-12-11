from pathlib import Path

import pytest

from ingest_epss import load_epss

RAW = sorted(Path("data/raw").glob("epss_*.csv.gz"))


@pytest.fixture(scope="module")
def epss():
    if not RAW:
        pytest.skip("no raw EPSS file in data/raw")
    return load_epss(RAW[-1])


def test_columns(epss):
    df, _ = epss
    assert list(df.columns) == ["cve", "epss", "percentile"]


def test_cve_ids_unique(epss):
    df, _ = epss
    assert df["cve"].is_unique


def test_scores_between_0_and_1(epss):
    df, _ = epss
    assert df["epss"].between(0,1).all()
    assert df["percentile"].between(0,1).all()


def test_no_missing_values(epss):
    df, _ = epss
    assert not df.isna().any().any()


def test_metadata_has_score_date(epss):
    _, meta = epss
    assert "score_date" in meta
