# Data Dictionary

## CISA Known Exploited Vulnerabilities (KEV)

**Source:**
https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
**Downloaded:** 2026-12-10
**Catalog version:** 2026.12.09
**Entries:** 1821 (matches the feed count)
**Raw file:** data/raw/kev_2026-12-10.json (not committed to git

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
| cwes | Related CWE weakness identifiers | Format to check |
