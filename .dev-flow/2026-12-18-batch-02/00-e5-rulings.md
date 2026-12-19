# E5 rulings — batch 2026-12-18-batch-02 (conductor)

## R0a, R0b, R1 (`e5-review-r0r1.md`)

- **Verdict: OK to advance.** 0 BLOCKER, 0 MAJOR, 5 MINOR.
- **E5-B9-1 → B9-4, first in the backlog.** A task with a non-string id empties that board's log,
  and explicit records write over-long ids as they are. The open app already refuses such ids,
  hence MINOR. Fix: swap the operands, filter the explicit records, and add a test.
- **E5-B9-2 → B9-5.** `LensBoard` inherits `log_next` without using it, and builds an unused
  baseline. No caller is affected today.
- **E5-B9-3/4/5 → B9-6.** Duplicated literals and dead or defensive code. A simplicity pass.

The MINORs are offered to the owner as an optional small fix before the batch closes, because
E5-B9-1 is cheap.

## R2, R3

These are reviewed after their E4, which waits for the owner's postmortem verdict.

## R2, R3 (`e5-review-r23.md`)

- **Verdict: OK to advance.** 0 BLOCKER, 0 MAJOR, 6 MINOR.
- **Fixed now, test first (crashes and wrong numbers are cheap to fix and would reach the owner):**
  - **E5-B9-6 (R3b):** the phase bars find the board's first phase by position, never by the name
    "Backlog". A case row is added for LLR-5985.4's phase-bars clause.
  - **E5-B9-7 (R3a):** the recompile at a date change is guarded as opening is. A raising
    compilation shows its notice and never ends the app.
  - **E5-B9-9 (on main too):** the FLOW view reads history lines with and without a UTC offset
    without raising.
  - **E5-B9-10 (on main too):** a lone surrogate in a board string never makes the report write
    fail unhandled. The app catches the error, says so, and writes nothing half-done.
  - **E5-B9-1 (from `e5-review-r0r1.md`, R1):** a task with a non-string id never empties the log,
    and explicit records cut over-long ids.
  - **R-E4-B9-17:** the 30-column case for LLR-5973.6, with the NC text corrected.
  - **E5-B9-11:** the small simplicity fixes.
- **Backlog:**
  - **E5-B9-8 → B9-9.** Each open reads and compiles the whole history on the UI thread: 655 ms on
    Linux against 1 s, and 1.9 s at 5× the records. The Windows CI timing is read at the push. If
    it fails, or a real board nears the bound, compilation moves to a worker, or the read is cached
    by size and modification time. That is recorded as a design choice for the owner.
  - **E5-B9-2..5 → B9-5/B9-6**, as ruled before.

## Fix pass (`evidence/e5-fixes.md`)

- All 7 items are done test first and GREEN. Each increment touches at most 2 of its own files.
- **R-E5-B9-1, the FLOW view's row (E5-B9-9).** No batch-9 increment owns `views.py`'s flow view.
  The requirement goes into the canon at the batch end, as an amendment of the FLOW view's canon
  rows (it reads lines with and without a UTC offset without raising), with its test.
- **R-E5-B9-2, TC-6214** (`test_status_line.py`, a frozen seat snapshot) misses R3a's `r` row. It is
  re-baselined in the batch-end corrective pass, like any other frozen key list the full battery
  finds.
