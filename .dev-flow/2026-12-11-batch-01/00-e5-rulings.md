# E5 rulings — batch 2026-12-11-batch-01

The conductor's (Opus 5.5) rulings on the E5 reviews (DeepSeek v4 Pro via Hermes, one pass each,
code and security lens).

## incC1 (`incC1/e5-review.md`: 0 BLOCKER, 0 MAJOR, 4 MINOR) — all to the backlog

- **E5-C1-1:** a board file that holds the same date in both `add` and `drop` stages it in both.
  The UI never produces that state (LLR-5405.3). **Backlog:** `staged_calendar` should keep it in
  `add` only.
- **E5-C1-2:** TC-5520 is marked `full`, but it feeds no control character. **Re-marked
  `partial`** in `02-test-cases-C1.md`. The refusal path is incB2's and is proven there.
- **E5-C1-3:** the holiday window follows the dropped dates' years with no bound. The `holidays`
  package clamps it and warns, and there is no DoS (0.06 s). **Backlog.**
- **E5-C1-4:** `_calendar_codes` reads only the first 10 `countries` entries, which predates this
  batch (incB4). **Backlog:** document the bound in I-C1-2.

## incC2 (`incC2/e5-review.md`: 0 BLOCKER, 2 MAJOR, 1 MINOR)

- **E5-C2-1 (MAJOR) → R-E5-1: `milestone_mark`'s late chip follows the unit.**
  - It paints `▲Nd` on the gantt milestone lane (`views.py:3052`) and in the milestone-toggle
    toast (`app.py:3617`).
  - R-E1-9 covers "every relative-day counter painted for a task in the TUI", and its site list
    missed this one.
  - Fixed in the increment, test first.
- **E5-C2-2 (MAJOR) → R-E5-2: the swimlanes counters follow the unit.** This covers
  `pressure_chip` (`views.py:1376`), `_grid_c_hub` (`views.py:1082`) and the lead tail
  (`views.py:1878`), through `lane_facts` carrying the board. The same principle applies, and it
  is fixed the same way.
- **E5-C2-3 (MINOR) → accepted: the record is corrected.** R-E4-1's note claimed the kanban card
  used to paint `·-2d` for a future stamp. `days_in_phase` already returned no negative age, so
  calendar mode on the kanban card is byte-identical before and after R-E4-1. The note in
  `incC2/e4-deviations.md` is corrected.
