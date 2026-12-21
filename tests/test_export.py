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


def test_compare_lists_are_ranked_highest_first():
    c = json.loads((DATA / "compare.json").read_text())
    scored = _metrics()
    scored = scored[scored["tier"] == "scored"]
    for col, rows in c.items():
        assert len(rows) == len(scored.dropna(subset=[col]))
        assert rows[0]["rank"] == 1
        values = [r["value"] for r in rows]
        assert values == sorted(values, reverse=True)
    ms = [r for r in c["cves"] if r["vendor"] == "microsoft"][0]
    assert ms["value"] == 19112
    rows = c["median_days_to_kev"]
    values = [r["value"] for r in rows]
    for r in (rows[0], rows[len(rows) // 2], rows[-1]):
        assert r["rank"] == 1 + sum(v > r["value"] for v in values)
