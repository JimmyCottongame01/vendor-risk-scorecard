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

## Vendor alias table (hand-built)

**Source:** `data/vendor_aliases.csv`, written by hand and committed. Two columns, `alias` and `canonical`, 23 rows.

**How it works:** Vendor names are first cleaned by `vendor_key` (lowercase, accents removed, letters and digits only). A cleaned name that matches an alias is replaced by its canonical vendor. This is applied to both the KEV vendor names and the NVD (CPE) vendor names.

**How the aliases were chosen:** By comparing KEV vendor names with the CPE vendors on the same CVE. A plain lowercase key matched 85.7% of KEV rows, dropping spaces and punctuation raised it to 90.7%, and the alias table raised it to 94.9%.

**Deliberately not merged:** Parent and acquired brands (Broadcom and VMware, Meta Platforms and WhatsApp, Progress and Telerik, TeleMessage and Smarsh, Hitachi Vantara and Hitachi) stay separate. WordPress plugins, OpenPLC and PEAR have no alias.

**Rules:**

- A CPE vendor of `-` means unspecified and is treated as no vendor (12 CVEs).
- A CVE counts once for every vendor with a vulnerable product listed, including vendors that bundle someone else's software.

## CVE-vendor table (derived)

**Source:** built by `src/build_vendor_cves.py`. One row per CVE and vendor. Saved to `data/processed/vendor_cves.parquet` (not committed, rebuild with the script).

**Size:** 371,110 rows, 36,210 vendors. 116,019 CVEs have no vendor and are left out and reported. 2,656 rows are KEV, because the 1,821 KEV CVEs include some that touch more than one vendor.

| Field | Description |
|---|---|
| cve_id | CVE identifier |
| vendor | Cleaned canonical vendor key |
| published | When NVD published the record |
| cvss_score | Base score, 0 to 10 |
| cvss_severity | NONE, LOW, MEDIUM, HIGH or CRITICAL |
| kev_date_added | Date CISA added it to KEV, blank if not in KEV |
| ransomware | KEV ransomware field, Known or Unknown, blank if not in KEV |
| in_kev | True if the CVE is in KEV |
| kev_owner | The vendor KEV names for the CVE, cleaned the same way |
| direct | True if in KEV and this vendor is the KEV owner, False means inherited |

## Vendor metrics table (derived)

**Source:** built by `src/vendor_metrics.py` from the CVE-vendor table. One row per vendor. Saved to `data/processed/vendor_metrics.parquet`.

**Tiers:** A vendor with 20 or more CVEs is `scored` (1,510 vendors) and its rates are reported. A vendor with fewer is `limited history` (34,700 vendors) and is listed with its counts but not rated or ranked. The cutoff (`MIN_CVES = 20`) was chosen from the data. Vendors with at least this many CVEs: 5 gives 6,032, 10 gives 3,004, 20 gives 1,510, 50 gives 580, 100 gives 303 and 500 gives 64. Only 415 vendors have any KEV CVE.

| Field | Description |
|---|---|
| vendor | Cleaned canonical vendor key |
| cves | Distinct CVEs credited to the vendor |
| kev | How many of those are in KEV |
| direct_kev | KEV CVEs where KEV names this vendor as the owner, the rest are inherited |
| ransomware_kev | KEV CVEs with known ransomware use |
| scored_cves | CVEs that have a CVSS score |
| high_crit | CVEs rated HIGH or CRITICAL |
| kev_since_launch | KEV CVEs published on or after 2021-11-03 |
| median_days_to_kev | Median days from NVD publication to KEV listing, only for CVEs published since the KEV launch |
| exploited_share | kev divided by cves |
| high_crit_share | high_crit divided by scored_cves |
| tier | scored or limited history |
| exploited_share_pct | Percentile of exploited_share among scored vendors only (0 to 100). Higher means a larger exploited share. Blank for limited history |
| high_crit_share_pct | Percentile of high_crit_share among scored vendors only (0 to 100). Higher means a larger HIGH or CRITICAL share. Blank for limited history |
| median_days_to_kev_pct | Percentile of median_days_to_kev among scored vendors only (0 to 100). Higher means SLOWER listing. Blank for limited history and for vendors with no median |

**Percentiles:** The three `_pct` columns show where a scored vendor sits among the other scored vendors on one metric. They are context only, with no weights and no combined score. Vendors with equal values share one percentile. Most scored vendors have no KEV CVEs at all, so they tie on `exploited_share_pct`, and any vendor with even a few exploited CVEs lands well above that group. A high percentile on `exploited_share` mostly means "has had exploited flaws", so read it next to the raw counts.

**Known limitations:**

- No single risk score is produced. The table reports facts and the customer decides what matters to them.
- Days to KEV measures time to listing, not first exploitation. KEV started on 2021-11-03 and loaded older CVEs on day one, so those are left out of the median. Dates are compared as calendar days. Same-day listings are 0, A negative value means CISA listed the CVE in KEV before NVD published its record (as of this build, one CVE, for Gitea, at -1 day).
- Read each median together with `kev_since_launch`. A median built from a few CVEs is unreliable.
- A vendor with few CVEs may simply be less studied, so low numbers are not evidence of safety.
- Vendors that bundle other vendors' software, such as Linux distributions, receive credit for those flaws. `direct_kev` separates what they own from what they inherit.

## Microsoft Patch Tuesday documents (MSRC)

**Source:** Microsoft Security Response Center CVRF API (v3.0, no key needed). `src/ingest_msrc.py` reads the release list, keeps the 130 regular "Month Year Security Updates" documents, saves each one to `data/raw/msrc/` (ignored by git, rebuildable), labels every record, and writes two tables: `data/interim/msrc_cves.parquet` (one row per CVE per month, ignored by git) and `data/processed/patch_tuesday_monthly.csv` (counts per month, committed).

**Groups:** Each record gets one group based on its product list.

| Group | Meaning |
|---|---|
| own | A CVE that affects at least one product that is not an Azure Linux or CBL-Mariner package |
| azure_linux | A CVE whose products are all Azure Linux or CBL-Mariner packages. These are mostly flaws in open-source software that Microsoft's Linux ships, so they are inherited exposure. They are reported as their own series, never dropped or blended into own |
| advisory | A record whose ID does not start with CVE- (for example ADV260002) |
| no_products | A record that lists no products (rare) |

**Monthly table fields (`patch_tuesday_monthly.csv`):** month (YYYY-MM), own, azure_linux, advisory, no_products, total.

**Known limitations:**

- February 2016 is missing: the API returned not-found for every spelling we tried. March 2016 exists but is an empty shell with no vulnerability records. Both are treated as no data, not as zero. The table has 130 months: January 2016, then April 2016 through December 2026.
- The month is the month of the document. For own records, the document month matches NVD's publish month for 94% of CVEs that could be compared. For azure_linux it is 88%.
- Azure Linux records appear even in documents for 2016 to 2018, long before the distribution existed (for example CVE-2016-6664 with a CBL Mariner 1.0 package). Microsoft added them to old documents later, so azure_linux counts are a snapshot taken on 2026-12-21 and may change if the data is pulled again. Read the azure_linux series as a different thing from own.
- Record-level release dates in the documents are all a placeholder (0001-01-01) and are not used.
- 7 exact duplicate rows were removed (5 in 2026-09, 1 in 2022-08, 1 in 2025-08).
- Two extra documents were left out on purpose: the December 2026 "Early Security Updates" release and a second May 2017 document. We have not yet checked whether the Early release contains CVEs that the regular December document lacks.
- About 12% of the December 2026 own CVEs (234 of 2,010) were not yet in our NVD table when it was pulled, so cross-checks against NVD cover most but not all of them.

## Volume comparison table (derived)

**Source:** built by `src/volume_comparison.py` from the NVD table and the MSRC monthly table. One row per month, January 2016 through December 2026. Saved to `data/processed/volume_comparison.csv`.

| Field | Description |
|---|---|
| month | Calendar month (YYYY-MM) |
| nvd_all | CVEs that NVD published that month, all vendors |
| own | Microsoft own-product CVEs in that month's Patch Tuesday document. Blank for 2016-02 and 2016-03 (no data, not zero) |
| nvd_all_x | nvd_all as a multiple of its 2025 monthly average (1.0 is a typical 2025 month) |
| own_x | own as a multiple of its 2025 monthly average |
| azure_linux | Azure Linux (formerly CBL Mariner) CVEs in that month's Patch Tuesday document. Blank for 2016-02 and 2016-03 (no data, not zero). A snapshot as of 2026-12-21 (see the MSRC section) |
| azure_linux_x | azure_linux as a multiple of its 2025 monthly average |

**Known limitations:**

- NVD was pulled on December 11, 2026, so the December 2026 NVD count covers only the first part of the month and should not be compared with the other months.
- The multiples are rounded to two decimals, and each series is compared with its own 2025 average, not with the other series.
- nvd_all includes Microsoft's own CVEs (about 13% of October 2026), so the two series overlap.
- The two columns use different month definitions: NVD's publish month and Microsoft's document month. For own CVEs these match about 94% of the time.
- The table shows timing and size. It cannot show why volume changed, so any claim about cause (for example AI-assisted discovery) is an interpretation and not a result.

## Vendor monthly table (derived)

**Source:** built by `src/vendor_monthly.py` from the CVE-vendor table and the vendor metrics. Saved to `data/interim/vendor_monthly.parquet` (not committed; the script rebuilds it). One row per scored vendor per month in which it had at least one CVE, from January 2016. Months with no CVEs have no row, and the dashboard shows them as zero.

| Field | Description |
|---|---|
| vendor | Vendor key |
| month | Calendar month (YYYY-MM) of the CVE's NVD publish date |
| cves | Distinct CVEs published that month with this vendor credited |
| kev | Of those, how many are in KEV today. Counted by the month the CVE was published, not the month CISA listed it, so CISA's November 2021 backfill does not appear as a spike |

**Known limitations:**

- 1,407 of the 1,510 scored vendors appear. The other 103 have no CVEs since 2016 in this data, and their profiles say so.
- Recent months have had little time to reach KEV, so kev runs low for them.
- Months where NVD attached vendor data to few of its CVEs (see the coverage table) understate cves.

## Data coverage table (derived)

**Source:** built by `src/vendor_monthly.py` from the NVD table and the CVE-vendor table. Saved to `data/processed/vendor_data_coverage.csv`. One row per month, January 2016 through December 2026.

| Field | Description |
|---|---|
| month | Calendar month (YYYY-MM) of the NVD publish date |
| nvd_cves | CVEs NVD published that month, all vendors |
| with_vendor | Of those, how many have a vendor in our CVE-vendor table |
| share | with_vendor divided by nvd_cves |
| incomplete | True when share is below 0.45. The dashboard shades these months |

**Known limitations:**

- Months flagged incomplete: May 2017 and August through December 2026.
- From August 2026 the share fell from about half or more through July to 0.07 in December. From March to October 2026, with_vendor stayed roughly flat at 4,000 to 5,500 a month while NVD's total about tripled. We have not established why. One possible explanation is that NVD added vendor details to new CVEs more slowly than they arrived, which we have not tested.
- May 2017 is flagged because a bulk batch of about 4,155 CVEs was published that month and only 1,010 of them have a vendor. The vendor-attributed count itself looks normal, so the flag over-warns for that month.
- December 2026 is also a partial month, because NVD was pulled on December 11.
- The threshold of 0.45 is a judgment call. The dashboard never scales counts up to make up for the gap.

## Top CVEs table (derived)

**Source:** built by `src/vendor_top_cves.py` from the CVE-vendor table, the NVD table and the vendor metrics. Saved to `data/interim/vendor_top_cves.parquet` (not committed). Up to 10 CVEs for each scored vendor (15,100 rows for 1,510 vendors).

| Field | Description |
|---|---|
| vendor | Vendor key |
| cve_id | CVE ID |
| published | NVD publish date and time |
| cvss_score | CVSS base score from NVD. Blank if NVD gives none |
| cvss_severity | NVD's severity label for that score |
| in_kev | True if the CVE is in the CISA KEV list |
| description | NVD's description, cut to 240 characters |

**Ordering:** exploited (in KEV) first, then highest CVSS score, then newest. A CVE with no score sorts after those with one. "Top" means this ordering and is not a risk judgment.

## Dashboard data files (`docs/data/`)

**Source:** written by `src/export_dashboard_data.py`. These files are committed so the page works without rebuilding anything (about 13 MB in all). Missing values are written as `null`.

| File | Contents |
|---|---|
| index.json | Every vendor (36,210): vendor, tier, cves, kev. Used by the search box |
| vendors/`<vendor>`.json | One file per scored vendor (1,510): its metrics row, its monthly counts and its top CVEs |
| coverage.json | The data coverage table |
| volume.json | The volume comparison table |
| compare.json | For six attributes (cves, kev, ransomware_kev, exploited_share, high_crit_share, median_days_to_kev), every scored vendor with a value, as vendor, value and rank, in rank order |

**Ranks:** rank 1 is the highest value, which for median_days_to_kev means the slowest. Vendors that tie share a rank and the next rank skips ahead. A vendor with no value for an attribute (for example no median days to KEV) is left out of that attribute's list. Ranks are context only and are not a score.
