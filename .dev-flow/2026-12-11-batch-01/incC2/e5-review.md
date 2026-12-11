Review complete. One pass, code+security lens, no files changed. Increment: incC2, the counters setting (US-5402, R-E1-8..13), at the GREEN commit `bb3a9e5` (diff `5242e7f..HEAD`). Every listed counter site of R-E1-9 plus R-E4-1 is implemented; the lenient reader, the Setup row, the gap rule and the arithmetic cost floor all hold. Two painted counter seats that R-E1-9's survey missed stay in calendar days on a working-day board.

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E5-C2-1 | design-gap | MAJOR | `milestone_mark`'s late chip is a `▲Nd` due counter painted in the TUI and it was never migrated. `milestone_mark` returns `f"▲{(today - d).days}d"` (views.py:2715) in calendar days whatever the unit; `gantt_milestone_row` pass 3 paints that chip text on the gantt's milestone lane (views.py:3052-3053: `if chip.startswith("▲"): text, tone = chip, "over"`), and `action_milestone_toggle`'s toast paints ` · {chip}` (app.py:3617-3618). On a `workdays` board a late milestone reads `▲7d` on the gantt lane while the adjacent migrated `gantt_milestone_chip` reads `▲5wd` (probe below). R-E1-9's list (`00-e1-rulings.md:69-80`) does not name it, and TC-5572 pins `gantt_milestone_chip` but never `milestone_mark`, so no test catches it. | views.py:2700-2716 (chip), 3052-3053 (painted); app.py:3617-3618 (toast); 00-e1-rulings.md:69-80 (R-E1-9 list); tests/test_counters.py (no `milestone_mark` case) | Extend R-E1-9 (and HLR-5413/5414's "listed counter" scope) to name `milestone_mark`'s late chip; compute the chip through `counter_days`/`_counter_unit` so the gantt lane and the toast read `wd`; update the graph and add a test case (a `workdays` board, late milestone → `▲5wd` on the lane). |
| E5-C2-2 | design-gap | MAJOR | The swimlanes view paints project/lane due counters in calendar days. `lane_facts` computes `due_in`/`start_in`/`worst` with raw `(d - today).days` (views.py:988-991) and `LaneFacts` carries no board or unit, so `pressure_chip` (views.py:1376-1390, `▲Nd`/`+Nd`/`{due_in:+d}d`, painted by `lead_band` at 1837), `_grid_c_hub` (views.py:1082, `▲Nd`, painted via `_grid_sediment_rows` at 1092/1171) and the lead tail `tok = f"▲{d}d"` (views.py:1877-1878) all stay `d` in a working-day board. Probe below: `pressure_chip -> '▲7d'` and `_grid_c_hub -> 'Dec 4 ▲7d ·1'` on a `workdays` board while the migrated `_due_fact` on the same board reads `5wd late`. Same class as the listed `_due_fact` (a project's due), so it is in scope; R-E1-9 missed it and no increment test covers it. | views.py:975-1000 (lane_facts), 1376-1390 (pressure_chip), 1082 (_grid_c_hub), 1877-1878 (lead tail), 1837/1968 (painted); 00-e1-rulings.md:69-80 | Extend R-E1-9 to name the swimlanes view's due counters (`pressure_chip`, `_grid_c_hub`, the lead tail `▲Nd`); thread the board (or the counter unit) into `LaneFacts`/`pressure_chip`/`_grid_c_hub` and migrate them; update the graph and add tests. |
| E5-C2-3 | impl | MINOR | R-E4-1's note claims a calendar-mode change that never happened: "a phase stamp in the future … used to paint `·-2d` on the kanban card and now paints `·0d`". `_card_meta` already called `days_in_phase` (models.py:885-893), which clamps to `max(0, …)`, so `·-2d` was never painted. No code defect, but the increment's own evidence states a false effect. | e4-deviations.md:24-26; models.py:885-893; git diff (views.py `_card_meta`) | Correct the R-E4-1 note: `_card_meta`'s calendar-mode output is unchanged (the future-stamp case already read `·0d`). |

## Runs

Run 1 — the increment's own tests, at the GREEN commit (25 passed):

```
$ PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_counters.py tests/test_counters_app.py
.........................                                                [100%]
25 passed in 4.46s
```

Run 2 — the touched suites (setup calendar, the seams whose signatures changed, and the three E4 re-baselined files), 377 passed:

```
$ ... tests/test_setup_calendar.py tests/test_setup_calendar_app.py tests/test_kanban_readable.py tests/test_gantt_board.py tests/test_project_finish.py tests/test_present_room.py tests/test_present_rulers.py tests/test_boards_home.py
377 passed in 68.44s
```

Run 3 — calendar-mode byte-identity (the committed golden frames, LLR-5413.1 / AT-5414), 38 passed:

```
$ ... tests/test_band_shed.py tests/test_perf_floor.py
38 passed in 13.04s
```

Run 4 — hostile board content (wrong types, huge lists, control characters) through the counter path, no raise, bounded:

```
counter_mode: calendar=5 / [] / {"counters":7} / {"counters":["calendar"]} /
  "calendar\x00" / 10 MB string / 100k-element list / dict  ->  "calendar" (no raise)
counter_days workdays_holidays with a 15k-entry `add` list -> 9 (bounded, no raise)
_workdays_between == day-by-day reference on every example pair: mismatches []
far 2026-12-11 -> 2028-12-11 = 491, is_workday calls = 2  (LLR-5416.1: <= 60 held)
```

Run 5 — the missed seats (E5-C2-1, E5-C2-2), workdays board, TODAY 2026-12-11, due 2026-12-04:

```
calendar        gantt_milestone_chip='▲7d'      milestone_mark chip='▲7d'
workdays        gantt_milestone_chip='▲5wd'     milestone_mark chip='▲7d'   <- missed seat
workdays_holidays gantt_milestone_chip='▲5wd'   milestone_mark chip='▲7d'

calendar   pressure_chip -> '▲7d'   _grid_c_hub -> 'Dec 4 ▲7d ·1'   _due_fact -> '7d late'
workdays   pressure_chip -> '▲7d'   _grid_c_hub -> 'Dec 4 ▲7d ·1'   _due_fact -> '5wd late'  <- missed seats
```

Run 6 — the tests can fail (mutation: `counter_mode` forced to `"workdays"`; the leniency cases go RED):

```
>       assert counter_mode(b) == "calendar"
E       AssertionError: assert 'workdays' == 'calendar'
FAILED tests/test_counters.py::test_TC_5543_an_unreadable_counters_value_counts_calendar_days
FAILED tests/test_counters.py::test_TC_5542_a_board_without_a_calendar_dict_counts_calendar_days
2 failed
```

Verified by code read (no run needed): I-C2-1 `counter_mode(board) -> str` and I-C2-2 `counter_days(a, b, board, task=None, *, project_id=None) -> int` match `interfaces.md` verbatim (models.py:2308, 2321); calendar mode is `(b - a).days`; every R-E1-9 site plus `_card_meta` (R-E4-1) passes `task`/`project_id` through `counter_days`; the only write of `settings["calendar"]["counters"]` is `calendar_setting(..., counters=…)` in `action_setup_save` (app.py:4363-4369) — the staged cycle mutates `_setup_state` only, and `esc` leaves the board file byte-identical (TC-5554).

## full/partial re-check

Every LLR row is marked `full` and each test does cover the full threshold it names: TC-5541 (3/3 units), TC-5542 (3/3), TC-5543 (6/6), TC-5551 (3/3 labels), TC-5552/5555 (3/3 cycle steps each), TC-5553 (3/3 saves), TC-5554 (1/1), TC-5561 (5/5 token-level; the golden-frame clause is held by test_band_shed/test_perf_floor), TC-5562 (6/6), TC-5563 (3/3), TC-5564 (2/2), TC-5571 (5/5), TC-5572 (4/4), TC-5573 (3/3), TC-5574 (2/2), TC-5575 (4/4), TC-5581 (3/3), TC-5582 (3/3), TC-5591 (3/3), TC-5592 (1/1). The HLR rows are all marked `partial` — correct per E3-C2-6, since each AT covers a subset of its HLR's LLRs and HLR-5416 is validated by TC-5591/TC-5592, not an AT. No mark needed changing.

## verdict: 0 BLOCKER, 2 MAJOR, 1 MINOR

## checks not run

- Full 4629-test suite: ~21 minutes; the integrated run is already captured in `evidence/full-suite-integrated.txt` (4629 passed, 10 failed, 39 skipped) and the five batch-caused failures listed there (R-E4-3 `_PresentGeo.board`, TC-2203) are fixed — my Run 2 covers `test_present_room`, `test_present_rulers` and `test_boards_home` and they pass. The remaining five (TC-2409, AT-2601 ×2, `test_precommit_gate`, AT-4656) are pre-existing and touch none of this batch's changed files.
- Repo-wide secret/credential scan: the increment writes a fixed three-value enum read leniently and fixed literal tokens; no credential surface is touched.
- A live manual TUI walk (no Textual pilot): the key paths are exercised by the pilot tests (TC-5552..5555, AT-5411..5414), which pass.
