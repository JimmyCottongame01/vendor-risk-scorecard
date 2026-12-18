"""Vendor helpers: turn NVD and KEV vendor names into one shared key."""
import re
import unicodedata
import csv



def vendor_key(name):
    """Lowercase a vendor name and keep only its letters and digits."""
    name = unicodedata.normalize("NFKD", name or "")
    name = name.encode("ascii", "ignore").decode().strip().lower()
    return re.sub(r"[^a-z0-9]+", "", name)



def vendors_of(vendor_products, aliases=None):
    """Unique vendor keys from a list of 'vendor:product' paris."""
    aliases = aliases or {}
    found = []
    for pair in vendor_products:
        vendor = vendor_key(pair.split(":")[0])
        vendor = aliases.get(vendor, vendor)
        if vendor and vendor not in found:
            found.append(vendor)
    return found



def load_aliases(path="data/vendor_aliases.csv"):
    """Read the alias table into a dictionary: alias -> canonical vendor."""
    with open(path, newline="") as f:
        return {row["alias"]: row["canonical"] for row in csv.DictReader(f)}



def canonical_vendor(name, aliases):
    """Clean a vendor name, then apply its alias if it has one."""
    key = vendor_key(name)
    return aliases.get(key, key)
