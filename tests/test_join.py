from pathlib import Path

import pytest

from ingest_epss import load_epss
from ingest_kev import load_kev
from join_kev_epss import join_kev_epss

KEV_RAW = sorted(Path("data/raw").glob("kev_*.json"))
EPSS_RAW = sorted(Path("data/raw").glob("epss_*.csv.gz"))



@pytest.fixture(scope="module")
def merged():
    if not KEV_RAW or not EPSS_RAW:
        pytest.skip("raw KEV or EPSS file missing in data/raw")
    kev, _ = load_kev(KEV_RAW[-1])
    epss, _ = load_epss(EPSS_RAW[-1])
    return kev, join_kev_epss(kev, epss)



def test_join_keeps_every_kev_row(merged):
    kev, joined = merged
    assert len(joined) == len(kev)



def test_nearly_all_kev_entries_have_epss(merged):
    _, joined = merged
    assert joined["epss"].notna().mean() >= 0.99




