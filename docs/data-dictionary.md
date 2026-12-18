# Data Dictionary

## CISA Known Exploited Vulnerabilities (KEV)

**Source:**
https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json

**Downloaded:** 2026-12-10

**Catalog version:** 2026.12.09

**Entries:** 1821 (matches the feed count)

**Raw file:** data/raw/kev_2026-12-10.json (not committed to git)

| Field | Description | Notes |
|---|---|---|
| cveID | CVE identifier | Unique per row (tested) |
| vendorProject | Vendor or project name as CISA lists it | Not yet normalized; basis for vendor grouping |
| product | Product name | |
| vulnerabilityName | CISA's short title for the vulnerability | |
| dateAdded | Date the entry was added to KEV | Text in the raw file; parsed to a date in cleaning |
| shortDescription | Short description of the issue | |
| requiredAction | Remediation action CISA recommends | |
| dueDate | Remediation due date for U.S. federal civilian agencies | |
| knownRansomwareCampaignUse | Whether use in ransomware campaigns is known | Known: 363, Unknown: 1458 |
| forensicTriage | Yes/No flag | Yes: 132, No: 1689. Meaning to confirm from CISA's schema |
| notes | Free-text notes and reference links | |
| cwes | Related CWE weakness identifiers | List of CWE IDs, for example [CWE-20] |

## FIRST EPSS (Exploit Prediction Scoring System)

**Source:** https://epss.cyentia.com/epss_scores-current.csv.gz

**Downloaded:** 2026-12-11

**Model version:** v2026.06.15

**Score date:** 2026-12-11T12:00:20Z

**Rows:** 425631

**Raw file:** data/raw/epss_2026-12-11.csv.gz (not committed to git)

**Format note:** The first line of the raw file is a comment holding the model version and score date. The loader skips it as data but keeps it as metadata.

| Field | Description | Notes |
|---|---|---|
| cve | CVE identifier | Unique per row (tested). Join key to KEV cveID |
| epss | Estimated probability of exploitation activity, 0 to 1 | Recomputed daily, so it changes over time |
| percentile | Share of scored CVEs at or below this score, 0 to 1 | |

## Derived table: KEV joined with EPSS

**Built by:** src/join_kev_epss.py

**Saved as:** data/interim/kev_epss.parquet (not committed to git; rebuild from raw files)

**Method:** Left join of KEV to EPSS on KEV cveID = EPSS cve. Every KEV row is kept, and each gets its EPSS score and percentile when one exists.

**Result on the 2026-12-09 KEV snapshot and 2026-12-11 EPSS snapshot:** 1821 rows in, 1821 rows out; all 1821 KEV entries matched an EPSS score.

**Columns:** All KEV columns, plus epss and percentile (the EPSS cve column also carries over, so 15 columns total).

**Tests:** The join must keep every KEV row, and at least 99 percent of KEV entries must have an EPSS score.

## NIST National Vulnerability Database (NVD)

**Source:** https://services.nvd.nist.gov/rest/json/cves/2.0 (API key required for the faster rate limit)

**Downloaded:** 2026-12-11 evening to 2026-12-12 overnight, by src/download_nvd.py

**Records:** 445469, all unique, matching the total NVD reported on the last page

**Raw files:** data/raw/nvd/page_*.json, 223 pages of up to 2000 records, 2.1 GB (not committed to git; saved exactly as received)

**Tests:** tests/test_nvd.py checks the record count against the reported total, duplicate IDs, and the CVE ID format

**Top-level response fields:** resultsPerPage, startIndex, totalResults, format, version, timestamp, vulnerabilities

**Fields seen inside each record's cve section:** id, sourceIdentifier, published, lastModified, vulnStatus, cveTags, descriptions, affected, metrics, weaknesses, configurations, references

**Known variation between records:**

- Some records have no configurations section (seen on a newly published record with status Deferred), so parsing must not assume it exists.
- Some records name the vendor and product as free text in the affected section; vendor names are not standardized.
- The scoring systems under metrics differ by record (seen: cvssMetricV40, cvssMetricV31, ssvcV203).

## Parsed NVD table (derived)

**Source:** built from the raw NVD pages by `src/parse_nvd.py`. One row per CVE. Saved to `data/interim/nvd.parquet` (not committed, rebuild with the script).

**Rows:** 445,469, matching the downloaded total.

| Field | Description |
|---|---|
| cve_id | CVE identifier, unique |
| published | When NVD published the record |
| last_modified | When the record last changed |
| status | NVD processing status (for example Deferred) |
| description | English description text |
| cvss_version | Which scoring entry was used, as the NVD key name (for example cvssMetricV31). Newest version first |
| cvss_score | Base score, 0 to 10 |
| cvss_severity | NONE, LOW, MEDIUM, HIGH or CRITICAL |
| cwes | List of weakness IDs (for example CWE-94) |
| vendor_products | List of vendor:product pairs from CPE entries marked vulnerable |

**Coverage (checked 2026-12-15):** 94% have a score, 93% have a CWE, 74% have a vendor:product.

**Known limitations:**

- One score is kept per record: the newest version, with a Primary entry preferred over a Secondary one. A Secondary score comes from a source other than NVD.
- Vendor names are raw from the CPE data and not yet normalized, so one vendor can appear under several spellings.
- About 26% of records have no vendor:product. Likely newer records still awaiting analysis (to confirm). Some may carry free-text `affected` data that is not used yet.
