# Batch-end corrective passes — batch 2026-12-11-batch-02

## R-BE-5 — a long title keeps its link and image counts whole

- **Found on:** the batch-end captures (`captures/pad-add-to-task-196x62.png`, first shot). Note 2,
  whose first line was long, showed no `↗ 2 links` in the rail.
- **Cause:** `rail_rows` appended the counts after the title, then cut the whole row to the rail's
  width, so a long title pushed the counts out. The shipped `▣ N` image count had the same gap,
  and incD1 added the link count the same way. No requirement covered a long title with counts.
- **Requirement:** LLR-5505.1 (the count "two spaces after the note's title") and the owner's
  intake: «Me ayuda a no perderme de información».
- **Fix:** the title is cut with `…` to leave room, and the counts stay whole at the row's end. A
  title with no counts is cut as before. When fewer than 4 cells would remain for the title, the
  row is cut as before.
- **Files:** `taskboard/app.py` (`rail_rows`), `tests/test_capture_links.py` (TC-5734).
- **Proof:** TC-5734 RED on `b659e30`. On `05c60e8` the capture family's 327 tests pass (links,
  links app, view, recent, wait, append).
