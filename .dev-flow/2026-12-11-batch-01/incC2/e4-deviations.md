# incC2 — E4 deviations and integration rulings

The implementer and tester are DeepSeek v4 Pro (Hermes), each in its own worktree from
`5242e7f`, where incC1 is built. The integrator is Opus 5.5.

## The implementer's deviations (`evidence/e4-implementer-handback.md`)

1. `_kanban_band_geometry` and `legend_entries` also thread `board`. **Accepted:** they call
   `_rail_cells`, which needs it, and E3-C2-4's caller list missed them.
2. `AgendaItem.board` and `PersonItem.board` are annotated `Board | None`. **Accepted:** the change
   is to the type only.
3. `counter_days` counts with a private arithmetic `_workdays_between` (whole weeks plus the
   remainder, minus the holidays in the range). It does not use the linear
   `dates.workdays_between`. **Accepted:** this is R-E1-13's form, needed for R-E1-30's bound, and
   it equals the day-by-day count on every example.

## Integration rulings (conductor)

- **R-E4-1 — the kanban card's age is a counter too.** R-E1-9 named the card age only at
  `card_cell`, the lanes card. The kanban card paints its age in `_card_meta`, which still wrote
  `·Nd` in calendar days. AT-5412 found it: a `workdays` board showed `·7d` on the kanban.
  - Fixed in `_card_meta` (`views.py`, in the slice's file) through the same `_age_count` and
    `_counter_unit` as `card_cell`.
  - No effect in calendar mode (E5-C2-3 corrected this note): `_card_meta` already called
    `days_in_phase` (`models.py:885-893`), which clamps to `max(0, …)`, so a phase stamp in the
    future (clock skew) already read `·0d` — `·-2d` was never painted and the kanban card's
    calendar-mode output is byte-identical before and after R-E4-1. The no-negative-age rule
    E3-C2-5 set for the other age seats is what `days_in_phase` already did.
  - The requirement text of LLR-5414.3 is unchanged ("the card age"). Its slice row now names
    `_card_meta` beside `card_cell`.
- **R-E4-2 — the new counter parameters are optional.** `gantt_due_chip(…, board=None, task=None,
  *, project_id=None)` and `_due_fact(d, today, board=None, project_id=None)`. `counter_mode(None)`
  reads `calendar`.
  - Callers on the pre-incC2 signature keep their calendar-day output, so four existing tests
    pass unedited: `test_kanban_readable` TC-306, `test_gantt_board` TC-104 and
    `test_project_finish` TC-5141 ×2.
  - The implementer had listed them as findings.
- **AT-5402 (incC1) updated for R-E1-25.** From incC2 on, the Setup save writes `counters`
  always. The expected setting gains `"counters": "calendar"`. The change follows the
  requirement; the test is not weakened.

## The tester's defect fixed at integration

- TC-5553 assumed that every reopened Setup starts at `calendar`. LLR-5412.1 stages the saved
  unit, so after saving `workdays` the next cycle starts there. The test now cycles from the
  staged value to each target.

## Result

`tests/test_counters.py`, `tests/test_counters_app.py`, the incC1 files, and the suites whose
private seams changed signature give 484 passed. The full suite on this tree is in
`evidence/full-suite-integrated.txt`.

## The full suite on the integrated tree (`evidence/full-suite-integrated.txt`)

The run gave 4629 passed, 10 failed and 39 skipped. Five failures are the pre-existing ones
(TC-2409, AT-2601 ×2, `test_precommit_gate`, AT-4656). The other five were caused by this batch:

- **R-E4-3 — `_PresentGeo.board` is optional (default `None`).** incC2 added it as a required
  field, and the present-view tests build `_PresentGeo` without it (TC-1608 ×2, TC-1601 ×2).
  `None` reads calendar days, as in R-E4-2.
- **TC-2203 `no_label_is_the_base_frame`, re-baselined for Setup.** incC1 changed the frame on
  purpose (LLR-5401.1/.2): the calendar section, and ` · calendar` in the header. The test
  already re-baselines gantt, kanban and the chain map this way:
  - the frame is compared against the shipped painter `render_setup`;
  - the captured header and its spans must be a prefix of today's, with the same styles.

  incC1's E4 touched-suite selection missed `test_boards_home.py`, and the full suite found it.

After the fixes, `test_boards_home`, `test_present_room` and `test_present_rulers` give 55 passed.
