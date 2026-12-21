import json
from pathlib import Path

import pandas as pd

DATA = Path("docs/data")


def _reject(token):
    raise ValueError(f"invalid JSON constant: {token}")


def _metrics():
    return pd.read_parquet("data/processed/vendor_metrics.parquet")


def test_one_file_per_scored_vendor():
    m = _metrics()
    scored = set(m.loc[m["tier"] == "scored", "vendor"])
    files = {p.stem for p in (DATA / "vendors").glob("*.json")}
    assert files == scored


def test_search_index_lists_every_vendor():
    idx = json.loads((DATA / "index.json").read_text())
    assert len(idx) == len(_metrics())


def test_no_nan_tokens_in_any_file():
    for p in DATA.rglob("*.json"):
        json.loads(p.read_text(), parse_constant=_reject)


def test_microsoft_file_has_the_expected_shape():
    d = json.loads((DATA / "vendors" / "microsoft.json").read_text())
    assert d["metrics"]["kev"] == 410
    assert d["monthly"][0]["month"] == "2016-01"
    assert len(d["top"]) <= 10
