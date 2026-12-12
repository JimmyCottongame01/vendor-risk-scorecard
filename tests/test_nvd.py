import json
from pathlib import Path


import pytest


PAGES = sorted(Path("data/raw/nvd").glob("page_*.json"))



@pytest.fixture(scope="module")
def nvd():
    if not PAGES:
        pytest.skip("no NVD pages in data/raw/nvd")
    ids, total = [], None
    for p in PAGES:
        with open(p) as f:
            d = json.load(f)
        total = d["totalResults"]
        ids.extend(v["cve"]["id"] for v in d["vulnerabilities"])
    return ids, total



def test_record_count_close_to_reported_total(nvd):
    ids, total = nvd
    assert abs(len(ids) - total) / total < 0.001



def test_few_duplicate_ids(nvd):
    ids, _ = nvd
    assert (len(ids) - len(set(ids))) / len(ids) < 0.001



def test_all_ids_look_like_cves(nvd):
    ids, _ = nvd
    assert all(i.startswith("CVE-") for i in ids)
