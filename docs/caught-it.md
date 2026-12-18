# Caught It

Errors caught in both directions: me catching Claude, and Claude catching me.

| Date | Who caught it | What was wrong | Fix |
|---|---|---|---|
| 2026-12-09 | Me (testing Claude) | Claude's key test returned data even without a valid key, so it did not prove the key worked | Compared a fake key (404) against the real key (200) |
| 2026-12-10 | Me | Claude did not know the KEV feed had a forensicTriage column and I was about to document fields from assumptions | Inspected real columns and value counts first; marked its meaning "to confirm" |
| 2026-12-11 | Claude | I left the model version out of the EPSS data dictionary entry; scores are not comparable across model versions | Added the Model version line and verified with tail |
| 2026-12-11 | Me (running Claude's command) | Claude's inspection command assumed every NVD record has a configuration section; it raised a KeyError on a newer record | Looked at the real structure, saved raw pages instead of picking fields early, and noted in dictionary that parsing must not assume that field |
| 2026-12-12 | Me (testing Claude) | Claude said a grep count would be a 1 after a typo fix; it was 2 because the KEV source URL also contains the word | Ran grep -n to see the matching lines instead of trusting the count |
| 2026-12-12 | Me (testing Claude) | Claude had me cut and retype a six-line block to add blank line | Pressing Enter at the end of each line was simpler and did the same thing |
| 2026-12-15 | Claude (catching me) | I typed weakness instead of weaknesses in a check, and .get() printed null, which looked like missing data | Claude spotted the spelling, we reran with the right key and saw CWE-94 |
| 2026-12-15 | Me | Two typos in my parser (a stray dot in the file pattern and a missing t in a key) made it silently return 0 rows | Read the Rows: 0 output and used grep -n to find both lines, then added coverage-floor tests so it cannot pass silently |
| 2026-12-18 | Claude (own mistake) | Claude's vendor key deleted accented letters, so a vendor with an accented name became a garbled key | Found while sorting real unmatched names, converted accents to plain letters first and added a test |
| 2026-12-18 | Claude (own mistake) | Claude applied the alias table to KEV names only, which broke Fortra because NVD lists it under both fortra and helpsystems | Spotted from the unmatched rows, checked the CPE vendors, then applied the aliases to both sides |
