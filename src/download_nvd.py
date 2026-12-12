"""Download the full NVD CVE database in pages, saving each page as raw JSON."""
import json
import os
import sys
import time
from pathlib import Path


import requests
from dotenv import load_dotenv


URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"
PAGE_SIZE = 2000
PAUSE = 6
OUT_DIR = Path("data/raw/nvd")



def fetch_page(start, key):
    for attempt in range(5):
        try:
            r = requests.get(
                URL,
                params={"resultsPerPage": PAGE_SIZE, "startIndex": start},
                headers={"apiKey": key},
                timeout=120,
            )
            if r.status_code == 200:
                return r.json()
            print(f"start={start}: HTTP {r.status_code}, retrying")
        except requests.RequestException as e:
            print(f"start={start}: {e}, retrying")
        time.sleep(30 * (attempt + 1))
    raise RuntimeError(f"giving up at startIndex {start}")



def main(max_pages=None):
    load_dotenv()
    key = os.environ["NVD_API_KEY"]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    start, total, fetched = 0, None, 0
    while total is None or start < total:
        path = OUT_DIR / f"page_{start:07d}.json"
        if path.exists():
            data = json.load(open(path))
        else:
            data = fetch_page(start, key)
            tmp = path.with_suffix(".tmp")
            with open(tmp, "w") as f:
                json.dump(data, f)
            tmp.replace(path)
            fetched += 1
            time.sleep(PAUSE)
        total = data["totalResults"]
        print(f"saved start={start} of {total}", flush=True)
        start += data["resultsPerPage"]
        if max_pages and fetched >= max_pages:
            break



if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
