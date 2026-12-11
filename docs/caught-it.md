# Caught It

Errors caught in both directions: me catching Claude, and Claude catching me.

| Date | Who caught it | What was wrong | Fix |
|---|---|---|---|
| 2026-12-09 | Me (testing Claude) | Claude's key test returned data even without a valid key, so it did not prove the key worked | Compared a fake key (404) against the real key (200) |
| 2026-12-10 | Me | Claude did not know the KEV feed had a forensicTriage column and I was about to documnet fields from assumptions | Inspected real columns and value counts first; marked its meaning "to confirm" |
| 2026-12-11 | Claude | I left the model version out of the EPSS data dictionary entry; scores are not comparable across model versions | Added the Model version line and verified with tail |
