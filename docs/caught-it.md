# Caught It

Errors caught in both directions: me catching Claude, and Claude catching me.

| Date | Who caught it | What was wrong | Fix |
|---|---|---|---|
| 2026-12-09 | Me (testing Claude) | Claude's key test returned data even without a valid key, so it did not prove the key worked | Compared a fake key (404) against the real key (200) |
