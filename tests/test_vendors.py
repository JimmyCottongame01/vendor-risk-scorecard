import pandas as pd

from vendors import canonical_vendor, load_aliases, vendor_key, vendors_of


def test_vendor_key_basics():
    assert vendor_key("D-Link") == "dlink"
    assert vendor_key("Palo Alto Networks") == "paloaltonetworks"


def test_vendor_key_drops_accents():
    assert vendor_key("Dassault Syst\u00e8mes") == "dassaultsystemes"


def test_vendor_key_handles_missing():
    assert vendor_key(None) == ""
    assert vendor_key("") == ""


def test_vendors_of_unique():
    pairs = ["microsoft:windows_10", "microsoft:sharepoint", "cisco:ios"]
    assert vendors_of(pairs) == ["microsoft", "cisco"]


def test_vendors_of_applies_aliases():
    pairs = ["helpsystems:goanywhere", "fortra:goanywhere"]
    assert vendors_of(pairs, {"helpsystems": "fortra"}) == ["fortra"]


def test_aliases_have_no_duplicates():
    with open("data/vendor_aliases.csv") as f:
        rows = f.read().splitlines()[1:]
    names = [r.split(",")[0] for r in rows if r]
    assert len(names) == len(set(names))


def test_aliases_do_not_chain():
    aliases = load_aliases()
    assert not set(aliases.values()) & set(aliases.keys())


def test_kev_vendor_match_rate():
    aliases = load_aliases()
    k = pd.read_parquet("data/interim/kev.parquet")
    n = pd.read_parquet("data/interim/nvd.parquet")
    m = k.merge(n, left_on="cveID", right_on="cve_id", how="left")
    assert m["cve_id"].notna().all()
    kev = m["vendorProject"].map(lambda x: canonical_vendor(x, aliases))
    cpe = m["vendor_products"].map(lambda x: vendors_of(x, aliases))
    ok = [x in y for x, y in zip(kev, cpe)]
    assert sum(ok) / len(ok) >= 0.93
