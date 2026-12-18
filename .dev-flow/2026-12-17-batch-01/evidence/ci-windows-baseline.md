# The Windows CI baseline — main fca3a06, run 50101233572 (2026-12-17)

The first run with `windows-latest` in the matrix, on the commit that added it. The owner approved
the job on 2026-12-17: «CI Windows + checklist».

| job | result |
|---|---|
| suite (3.12, ubuntu-latest) | 4 failed, 4901 passed, 39 skipped (30:53) |
| suite (3.12, windows-latest) | 2 failed, 4908 passed, 34 skipped (30:01) |

**ubuntu-latest** has the four pre-existing failures:
- TC-2409;
- AT-2601 ×2;
- AT-4656.

**windows-latest** has only AT-2601 ×2. TC-2409 and AT-4656 pass on Windows, and no failure occurs
on Windows alone.

Both batches of 2026-12-17 (`2026-12-17-batch-01` and `2026-12-17-batch-02`) are compared against
this run at their batch ends.
