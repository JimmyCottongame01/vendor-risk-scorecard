# Software Vendor Risk Scorecard

A BitSight-style risk scorecard for software vendors, built from public vulnerability data.

**Status:** In progress (started Dec 2026)

**Live dashboard:** https://jimmycottongame01.github.io/vendor-risk-scorecard/

## Why this exists

Most security work today is third-party risk, compliance, and governance. This project asks two questions. Which software vendors carry the most real-world risks? Can public data show it?

## Data sources

- CISA Known Exploited Vulnerabilities (KEV) catalog
- NIST National Vulnerability Database (NVD)
- FIRST Exploit Prediction Scoring System (EPSS)
- Microsoft Patch Tuesday data (MSRC)

## Method

Everything here is built from public data, pulled between December 10 and 21, 2026 (KEV on the 10th, EPSS and NVD on the 11th, Microsoft's documents on the 21st), by scripts in `src/` that anyone can re-run. `docs/data-dictionary.md` defines every column.

**1. Data.** The CISA KEV catalog (1,821 CVEs confirmed as exploited), NVD records for 445,469 CVEs (downloaded through NVD's API), and FIRST's EPSS scores. A CVE is a public ID for one vulnerability. NVD adds details to it (vendor, severity, dates), and KEV marks the ones CISA has confirmed are being exploited. EPSS scores were ingested and joined to KEV, but the vendor metrics below do not use them. Microsoft's monthly Patch Tuesday documents come from the MSRC API and are covered in part 4.

**2. Vendors.** NVD lists the products affected by each CVE, and each product has a vendor name. A CVE counts once for every vendor with a vulnerable product. A flag records whether the vendor owns the vulnerable code or inherits it from something it ships. Inherited CVEs count in full, because an inherited flaw is still a risk to anyone running the product.

**3. Metrics.** For each vendor: how many CVEs it has, how many are in KEV (and how many of those are in its own products or tied to ransomware), the share of its CVEs that are exploited, the share rated high or critical, and the median days from a CVE's publication to its KEV listing (only for CVEs published since KEV began in November 2021). Vendors with 20 or more CVEs are "scored". Vendors with fewer get counts only, because a rate based on a handful of CVEs misleads. Scored vendors also get a percentile and a rank for context. There is deliberately no combined score: no weights to argue over, and each number means one thing.

**4. Microsoft Patch Tuesday.** I downloaded 130 monthly security documents from Microsoft's MSRC API (January 2016, then April 2016 through December 2026) and filed each CVE under the month of the document it appears in. Each CVE is labeled `own` (at least one product that isn't Azure Linux), `azure_linux` (only Azure Linux products, formerly CBL Mariner), `advisory` (an ID that isn't a CVE), or `no_products`. Azure Linux is kept as its own series, never merged into Microsoft's own, so the inherited flaws stay visible. 7 exact duplicate rows were removed, with the count printed. To compare against the whole industry, I counted all CVEs per month in NVD and expressed each series as a multiple of its own 2025 monthly average. The AI-credit count comes from the credits in the December 2026 document, counting only credits that explicitly name an AI tool.

**5. The dashboard.** A static page (`docs/index.html`) designed to run on GitHub Pages with no server. A script exports small data files: a search index, one file per scored vendor, and a few shared tables. The page loads only what it needs. A vendor profile shows the metrics with percentiles and ranks, CVEs per month, KEV CVEs per month (counted by the month the CVE was published, so CISA's 2021 backfill doesn't look like a spike), a 6-month average, a top-ten CVE list (exploited first, then severity, then newest), and a comparison view that shows where the vendor sits for any one metric. Months where NVD has vendor data for under 45% of its CVEs are shaded, and the real counts are never scaled up.

## Key findings

Data pulled December 10 to 21, 2026 (dates in Method). These findings come from the Microsoft Patch Tuesday analysis. The dashboard itself states no conclusions, so people can reach their own.

**Volume surged in 2026.** Microsoft's own-product CVEs rose from 1,650 in 2025 to 11,551 in 2026, about 7 times as many, in a ramp that starts around April.

**It is industry-wide, with Microsoft rising faster.** All vendors in NVD ran at about 4.2 times a typical 2025 month in October 2026. Microsoft's own products ran at about 16.1 times.

**Azure Linux is tracked separately but counts.** Its CVEs, inherited from the software it packages, grew from 2,528 in 2025 to 12,167 in 2026. They are a real risk for anyone running it, so they stay in the data as their own series.

**AI-assisted discovery is in the data, but its role is not proven.** In December 2026, about 47 of 2,126 credits on Microsoft's advisories explicitly say an AI tool was used. The claim that AI is driving the surge is plausible and consistent with the data, but nothing here separates it from other causes.

## How to run it

Built and tested with Python 3.14 on Ubuntu (WSL 2). Raw downloads and rebuilt intermediate files are not stored in git, so the scripts rebuild them. The dashboard's finished data files in `docs/data/` are committed.

**Setup**

```bash
git clone https://github.com/JimmyCottongame01/vendor-risk-scorecard.git
cd vendor-risk-scorecard
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Put a free NVD API key in `.env` (`NVD_API_KEY=your_key`). The key stays on your machine and is never committed.

**Get the raw data.** Use today's date in the file names. The examples use the dates of this build.

```bash
mkdir -p data/raw/msrc
curl -L -o data/raw/kev_2026-12-10.json https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
curl -H "Accept: application/json" -o data/raw/msrc/updates.json https://api.msrc.microsoft.com/cvrf/v3.0/updates
```

Download the daily EPSS file (a `.csv.gz`) from the data page linked at https://www.first.org/epss/ and save it as `data/raw/epss_2026-12-11.csv.gz`.

**Build.** Each step reads what the one before it wrote. The NVD download and the Microsoft download take a while, because they fetch hundreds of pages and files politely.

```bash
python3 src/ingest_kev.py data/raw/kev_2026-12-10.json
python3 src/ingest_epss.py data/raw/epss_2026-12-11.csv.gz
python3 src/join_kev_epss.py
python3 src/download_nvd.py
python3 src/parse_nvd.py
python3 src/build_vendor_cves.py
python3 src/vendor_metrics.py
python3 src/ingest_msrc.py
python3 src/volume_comparison.py
python3 src/vendor_monthly.py
python3 src/vendor_top_cves.py
python3 src/export_dashboard_data.py
```

**View the dashboard.** The page loads its data files, so it needs a small local server:

```bash
python3 -m http.server 8000 --directory docs
```

Then open http://localhost:8000.

## Checks and tests

The project has 68 automated tests (`python3 -m pytest -q`). They check the real built data, so run the Build steps first. The checks that mattered most:

- **Counts match hand checks.** Microsoft's December 2026 document must split into 2,010 own, 1,752 Azure Linux and 1 advisory (checked by hand against the source), and Microsoft's October 2026 vendor count must equal 1,426.
- **Nothing is counted twice.** A test that no CVE repeats within a month found 7 exact duplicate rows in the Microsoft data. I checked that they were true duplicates, removed them on purpose, and the script prints the count.
- **Totals add up.** Monthly group counts sum to the monthly total, the search index lists every vendor, and each scored vendor has exactly one data file.
- **Rules are enforced.** Percentiles exist only for scored vendors. Ranks start at 1, sort from high to low, and are recounted independently to check how ties are handled. The data files cannot contain NaN values that would break the page.
- **Gaps stay gaps.** February and March 2016 stay blank and are never turned into zeros.
- **Rebuilds are reproducible.** Re-running every build step from the raw files reproduces the committed data exactly, and all tests pass.

Mistakes that tests or checks caught, mine and the AI's, are logged in `docs/caught-it.md`.

## How I Used AI

I designed this project and used Claude, an AI assistant, to build it.

**How I used it.** I decided what the project should answer, what each number should mean, and what the dashboard should show and leave out. I used Claude to turn those decisions into Python and HTML: the scripts, the tests and the page. Claude explained each command before I ran it, and I typed and ran every command myself, one step at a time, so I always knew what was happening to the data.

**How I kept it on track.** I checked the work against my design: whether the numbers matched the source, whether a change stayed inside what I had asked for, and whether the page said only what the data supports. Sometimes I had to step in to keep the AI on the main purpose of the project, and sometimes I took a different direction from what it suggested.

**An example.** I suspected that a typo could be letting the code run without crashing while quietly producing bad output. I had Claude help me look for that kind of problem quickly, and I fixed it. The code now stops loudly on a bad key instead of guessing.

**Records.** `ai-log/` has one entry per working day, and `docs/caught-it.md` lists the mistakes found along the way. The tests are described above.

## Limitations

- Scores vendors, not specific companies. A company's actual vendor list is not public data.
- Vendors come from NVD's product records. About a quarter of CVEs have no vendor there and are not counted for anyone.
- Vendors are counted under the name NVD uses. A short hand-made list (`data/vendor_aliases.csv`) merges name variants. Parent and subsidiary companies are not merged.
- A CVE counts once for every vendor with a vulnerable product, including vendors that ship someone else's code. The profile separates a vendor's own KEV CVEs from inherited ones, and inherited risk is never discounted.
- A KEV listing is the date CISA added a CVE to its list, not the date attacks began. A missing KEV entry is not evidence of safety.
- Recent CVEs have had little time to be exploited and listed, so KEV counts for recent months run low.
- From August 2026, NVD attached vendor data to a shrinking share of new CVEs (about 7% in December). Vendor totals and trends for those months are understated, and exploited shares for vendors whose CVEs are mostly recent can run slightly high. The charts shade the affected months and show the real counts, never scaled-up ones.
- NVD was pulled on December 11, so its December 2026 counts cover only the first part of the month. The charts say so.
- Vendors with fewer than 20 CVEs get counts only, with no rates, percentiles or ranks.
- Microsoft data for February and March 2016 is not in the source (February returns not found, March is an empty document). The charts show these as gaps, not zero.
- The Azure Linux series is a snapshot as of December 21, 2026. Microsoft added some Azure Linux entries to older monthly documents after the fact.
- The AI-credit count covers December 2026 only and counts credits that explicitly name an AI tool, so it is a floor, not a total.
- Planned (stretch goal): aggregate scores across a user-supplied vendor list.

## Author

Jimmy Cottongame, Tarleton State University (Information Systems). GitHub: JimmyCottongame01
