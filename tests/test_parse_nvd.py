import json
from pathlib import Path

import pandas as pd
import pytest


@pytest.fixture(scope="module")
def nvd():
    return pd.read_parquet("data/interim/nvd.parquet")



def test_row_count_matches_download(nvd):
    last_page = sorted(Path("data/raw/nvd").glob("page_*.json"))[-1]
    with open(last_page) as f:
        reported = json.load(f)["totalResults"]
    assert abs(len(nvd) - reported) / reported < 0.001



def test_cve_ids_unique(nvd):
    assert nvd["cve_id"].is_unique



def test_expected_columns(nvd):
    expected = [
        "cve_id", "published", "last_modified", "status", "description", "cvss_version", "cvss_score", "cvss_severity", "cwes", "vendor_products",
    ]
    assert list(nvd.columns) == expected



def test_scores_in_range(nvd):
    scores = nvd["cvss_score"].dropna()
    assert scores.between(0,10).all()



def test_severity_values(nvd):
    allowed = {"NONE", "LOW", "MEDIUM", "HIGH", "CRITICAL"}
    assert set(nvd["cvss_severity"].dropna().unique()) <= allowed



def test_score_coverage(nvd):
    assert nvd["cvss_score"].notna().mean() >= 0.90



def test_cwe_coverage(nvd):
    assert (nvd["cwes"].map(len) > 0).mean() >= 0.90



def test_vendor_coverage(nvd):
    assert (nvd["vendor_products"].map(len) > 0).mean() >= 0.70



def test_severity_present_wherever_score_exists(nvd):
    scored = nvd[nvd["cvss_score"].notna()]
    assert scored["cvss_severity"].notna().all()



def test_critical_severity_exists(nvd):
    assert (nvd["cvss_severity"] == "CRITICAL").sum() > 1000
