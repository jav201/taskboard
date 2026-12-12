# E3 rulings — batch 2026-12-11-batch-01

The conductor's (Opus 5.5) rulings on the three E3 reviews (`incC*/e3-review.md`, DeepSeek v4 Pro
via Hermes). Every finding gets a ruling. A MAJOR's ruling shows in the requirements and the
graph; `interfaces.md` is updated by the conductor.

## incC1 (0 BLOCKER, 3 MAJOR, 6 MINOR)

- **E3-incC1-1, E3-incC1-2 (MAJOR) → R-E3-1: one country order, `HOLIDAY_CODES`.**
  - The staged codes (`staged_calendar`) and the saved `countries` (`calendar_setting`) are both
    in `HOLIDAY_CODES` order, de-duplicated, whatever the order in the file.
  - `_calendar_codes` keeps input order, so both new functions sort by the `HOLIDAY_CODES` index
    after it.
  - New threshold: a file with `["US", "MX"]` stages and saves `["MX", "US"]`.
  - I-C1-2 and I-C1-3 are updated.
- **E3-incC1-3 (MAJOR) → accepted.** The five HLR case rows are re-marked `partial` where the
  review shows a missing alternative, or the missing alternative's case is added.
- **E3-incC1-4 (MINOR) → R-E3-2.** The preview lists up to five dates within the next 366 days;
  fewer when there are fewer, and `next off: none` when there are none (R-E1-22). The example
  generator is bounded to 366 days.
- **E3-incC1-5 (MINOR) → accepted.** AT-5402 drops its LLR-5404.4 claim, or presses `x`.
- **E3-incC1-6 (MINOR) → R-E3-3.** The staged shape is the dict of I-C1-4. `calendar_setting` takes
  a non-dict `old` as `{}`.
- **E3-incC1-7 (MINOR) → R-E3-4.** The preview reads today through the `models.date` seam, as
  `board_calendar` does. Tests freeze it (R-E3-15 of batch 2).
- **E3-incC1-8 (MINOR) → R-E3-5.** The full-list refusal comes first: a date that would move into
  a full list is refused, and both lists stay unchanged.
- **E3-incC1-9 (MINOR) → accepted.** One case asserts the inert counters row text
  `calendar days` (R-E1-33).

## incC2 (0 BLOCKER, 4 MAJOR, 2 MINOR)

- **E3-C2-1 (MAJOR) → accepted.** The graph and the slice take I-C2-2 verbatim:
  `counter_days(a, b, board, task=None, *, project_id=None)`. `_due_fact` passes `project_id`.
- **E3-C2-2 (MAJOR) → R-E3-6: every counter of a project's due passes `project_id`.** This covers:
  - `_due_fact`;
  - the gantt span row's due chip (`gantt_due_chip` from `views.py:3757`);
  - the present view's project due (`_present_due` from `views.py:7917`).

  The chip functions take `task=None, project_id=None` and pass them through.
- **E3-C2-3 (MAJOR) → accepted.** The counters row's `↵` case lives in `action_setup_edit`, the
  calendar-section branch incC1 adds (I-C1-4). LLR-5412.5 and its slice row name that route.
- **E3-C2-4 (MAJOR) → accepted.** The slice names every caller that threads `board`, `task` or
  `project_id`:
  - `_present_stack`, `_present_heading`, `_present_brief`, `_all_label`, `_person_when`;
  - `_PresentGeo`, which gains the board, or the callers pass it.

  It stays inside `views.py`, so the file budget is unchanged.
- **E3-C2-5 (MINOR) → accepted.** `_rail_cells` follows `card_cell`'s rule: no negative age, and no
  token for an unknown stamp.
- **E3-C2-6 (MINOR) → accepted.** The false AT-5412 trace on HLR-5416 is removed, and the subset
  rows are re-marked `partial`.

## incC3 (0 BLOCKER, 1 MAJOR, 5 MINOR)

- **E3-C3-1 (MAJOR) → R-E3-7: the project dialog gets its hint from its caller.**
  `ProjectModal(..., board_hint: str)`. Each caller (`ProjectPicker` and the app's
  new-project path) computes the hint from the board with one shared helper,
  `calendar_names(board) -> str`. It gives the on names joined by ` + `, or
  `no national holidays` (R-E1-28). The task dialog uses the same helper. Pinned as I-C3-2.
- **E3-C3-2 (MINOR) → R-E3-8.** `effective_country(board, task) -> str | None`: the task's own,
  then its project's, then `None`; never the board's codes. The gantt slot and the per-row
  shading read it. Pinned in I-C3-1.
- **E3-C3-3 (MINOR) → R-E3-9.** `_country_calendar` takes the year from the `models.date` seam,
  as `board_calendar` does, and keeps the same window, year − 1 to year + 8.
- **E3-C3-4 (MINOR) → accepted.** The graph pins the slot arithmetic: each of `task_row`'s three
  title sites gets `label_w − 3` for the title when the slot is on.
- **E3-C3-5 (MINOR) → R-E3-10.** "At least one drawn task row" means any task row the gantt frame
  builds before the window is cut to the screen, so scrolling never toggles the slot.
- **E3-C3-6 (MINOR) → accepted.** The `full`/`partial` marks are reconciled with the ATs.
