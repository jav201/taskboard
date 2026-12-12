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

## incC3 (`incC3/e5-review.md`, MiniMax-M4 after DeepSeek ran out of credit: 1 BLOCKER, 3 MAJOR, 5 MINOR)

The review's BLOCKER was confirmed by the conductor. On `f022d5e`, `tests/test_edit_window.py` and
TC-2605 give 18 failures that pass on `bb3a9e5`. The conductor's incC3 integration run had left
`test_edit_window.py` out. The batch's mutant battery gave 26/27, and its survivor NC-5425.5 is
E5-C3-3.

- **E5-C3-1 (BLOCKER) → R-E5-3: `Team` goes in the title row, and its hint goes into the first
  option.**
  - The approved mock (`MOCK_B6_DIALOG`) drew `Team` on a row of its own. A full row costs the
    notes one line, and at 80x24 the notes have exactly the 10 rows HLR-001 (AT-001, shipped)
    requires. Its hint label also overflows the chip row at every width.
  - The shipped requirement wins:
    - the `Team` select sits in the title row, after `Show in presentation`. The title row already
      took that flag for the same reason (LLR-1602.3).
    - the separate hint label is dropped from the task dialog. The first option reads
      `Default (India)` when the task's project has a country, and `Default (board)` otherwise.
    - the label updates live on a project change (R-E1-27).
  - `TAB_ORDER` gains `f-team` right after `f-present`, in the title row's order, and
    `tests/test_edit_window.py`'s `TAB_ORDER` is updated to match. The project dialog keeps its
    `Team` row and its `(board: …)` hint, because it has the room.
  - LLR-5423.2/.3/.7 are amended to the option label. **This deviates from the approved mock, and
    the owner sees it at the batch end.**
- **E5-C3-2 (MAJOR) → R-E5-4: the slot decision reads every task the gantt lists, folded or
  not.** R-E3-10 meant "the rows the frame would build at any fold or scroll". The condition now
  reads the gantt's task list before folding and windowing, so selection, folding and height
  never toggle the slot.
- **E5-C3-3 (MAJOR) → accepted.** TC-5645 asserts that the lane row draws no slot at all: the lane
  label equals the one drawn with no country anywhere, and its fixture puts a country on a lane
  member. Test first; NC-5425.5 must be KILLED on re-run.
- **E5-C3-4 (MAJOR) → accepted.** A test tells the project branch from the board. The date is a
  project-country holiday that is neither a weekend nor a board (MX/US) holiday, computed by the
  examples script. `effective_country` and `task_calendar` each fail with the project branch
  deleted.
- **E5-C3-5 (MINOR) → accepted.** TC-5642 asserts byte-identity against the frame with no country,
  as its threshold states.
- **E5-C3-6 (MINOR) → backlog.** `u` after one editor save restores the dates but not a country
  changed in the same save.
- **E5-C3-7 (MINOR) → already accepted** at E4 (`board_hint` optional, for `test_modal_keys`).
  I-C3-2 is annotated.
- **E5-C3-8, E5-C3-9 (MINOR) → accepted.** These are documentation fixes in `02-test-cases-C3.md`.

## The conductor's own E5 finding (from the captures)

- **R-E5-5 (MAJOR) — the Setup view follows its cursor.**
  - At 194x29, the owner's half split, the calendar section's lower rows were drawn below the
    screen. With the cursor on the counters row, neither that row nor the `next off:` preview was
    painted. `render_setup` drew every line and ignored the height it is given.
  - Found by `evidence/capture_batch3.py`'s Setup capture and a 194x29 probe. No reviewer caught it,
    because every test read the widget's whole text rather than the painted screen.
  - Fixed test first: TC-5538 at render level and AT-5406 on the painted screen, both RED before
    and GREEN after. HLR-5409 and LLR-5409.1 are added to incC1.

- **R-E5-6 (amends R-E5-3) — `Team` hides below 96 columns.**
  - The full suite on `121fbac` showed that R-E5-3's title-row seat broke another shipped rule at
    80x24: the title input fell to 13 cells, and TC-1605 requires 20. TC-4290 failed for the same
    reason.
  - At 80 columns there is no seat for a 20-cell select: the chip halves are full (77 of 78 cells
    for "when"; "what" overflows with the class select), and a row of its own costs the notes one
    of their 10 rows (HLR-001).
  - So `Team` keeps its title-row seat at a fixed 20 cells from 96 columns on, and is not displayed
    below. Tab skips it, and the task's country is kept on save.
  - The owner's terminals are 196 and 194 columns wide, so `Team` always shows there.
  - LLR-5423.8 is added; TC-5629 and the width-aware `TAB_ORDER` walk are RED before and GREEN after.
