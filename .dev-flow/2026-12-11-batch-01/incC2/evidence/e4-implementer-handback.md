All work is complete and verified. Here is the hand-back.

## Deviations from the graph

1. `_kanban_band_geometry` (and its caller `legend_entries`) had to thread `board` — it is a caller of slice #11 `_rail_cells` (which gains `board`), but the graph's/E3-C2-4's caller list did not name it. Necessary transitive threading, no design change.
2. `AgendaItem.board` / `PersonItem.board` field annotations changed `object` → `Board | None` (type-only, no behavior) so the threaded board reaches `counter_days` with a correct type.
3. `counter_days` counts with a private arithmetic `_workdays_between` in `models.py`, not the linear `dates.workdays_between` the edge names. This is R-E1-13's "whole weeks plus remainder minus holidays" form — the linear reference would exceed the 60-day-check bound. Verified equal to the day-by-day reference on every example pair.

Findings (tests that pin the pre-incC2 interface — left unedited per the role card):
- `test_setup_calendar_app.py::test_AT_5402_edit_and_save_writes_the_file` — pins incC1's save (no `counters` key); changed by LLR-5412.3 / R-E1-25 (the save writes `counters` always).
- `test_kanban_readable.py::test_TC_306` — calls `_due_fact(TODAY, TODAY)` with the old 2-arg signature; changed by slice #4 / R-E1-9 / E3-C2-1 (gains `board` + `project_id`).
- `test_gantt_board.py::test_TC_104_the_due_chip` — calls `gantt_due_chip` with the old 3-arg signature; changed by slice #7 (gains `board`).
- `test_project_finish.py::test_TC_5141_...` (both width params) — same `gantt_due_chip` old signature.

## Node examples — snippets, outputs, verdicts

Interpreter `/home/javierg/github/taskboard/.venv/bin/python`, run from the worktree root with `HOME` set to a temp dir; `taskboard.__file__` printed as `/home/javierg/github/taskboard-wt/c2-impl/taskboard/__init__.py`.

counter_mode (TC-5541/5542/5543) — leniency:
```
assert models.counter_mode(mk_board()) == "calendar"                       # no calendar
assert models.counter_mode(mk_board({"counters":"workdays"})) == "workdays"
assert models.counter_mode(mk_board({"counters":"workdays_holidays"})) == "workdays_holidays"
assert models.counter_mode(mk_board({"counters":"weekdays"})) == "calendar"   # unknown
assert models.counter_mode(mk_board({"counters":7})) == "calendar"            # non-string
assert models.counter_mode(mk_board({"counters":["calendar"]})) == "calendar"
assert models.counter_mode(mk_board({"counters":"calendar\x00"})) == "calendar"
assert models.counter_mode(mk_board(5)) == "calendar"                         # non-mapping
```
Output: `counter_mode leniency OK` → held.

counter_days (TC-5562/5563/5581/5582/5591, far range):
```
cd(b_cal, TODAY, date(2026,12,14)) == 3          # calendar
cd(b_wd,  TODAY, date(2026,12,14)) == 1          # +1wd
cd(b_wd,  TODAY, date(2026,12,12)) == 0          # Saturday -> today
cd(b_wd,  TODAY, date(2026,12,18)) == 5
cd(b_wd,  TODAY, date(2026,12,25)) == 10         # weekends only
cd(b_wh,  TODAY, date(2026,12,25)) == 9          # Christmas off
cd(b_wh,  TODAY, date(2027,1,1))  == 13          # New Year off
cd(b_wd,  date(2026,12,4), TODAY) == 5           # age
```
Output: `counter_days examples OK`; far range `counter_days(2026-12-11, 2028-12-11, workdays_holidays) = 491` (matches examples.json) and `arithmetic == linear reference on every example pair OK`. Day-check probe: `far range count: 491 | is_workday calls: 2` (`LLR-5416.1 far range: held ( 2 <= 60 day checks )`). → held.

Counter sites (all in a single token probe, workdays board unless noted) — output `ALL TOKEN PROBES PASS` / `ALL NODE EXAMPLES HELD`:
- reldue_token (TC-5562/5574/5564/AT-5413): `+1wd` (12-14), `today` (12-12, 12-11), `-5wd` (12-04), `""` (no due), `+9wd` (12-25, workdays_holidays) → held.
- date_chip (TC-5571/5561): `Dec 14 +1wd`, `Dec 4 -5wd`, `Dec 11 today`, calendar `Dec 14 +3d` → held.
- card_cell age (TC-5563/5561): `·5wd` (stamp 12-04, workdays), `·7d` (calendar) → held.
- _due_fact (TC-5571): `due +1wd`, `5wd late` → held.
- band_milestone_facts (TC-5572): ` · 5wd late`, ` · in 1wd` → held.
- _chainmap_tile / _chainmap_open_tile (TC-5572): late meta `▲5wd` → held.
- gantt_due_chip (TC-5572/5574): `▲5wd` late, `Dec 14` date, `no due` → held.
- gantt_milestone_chip (TC-5572/5574): `in 1wd`, `▲5wd`, `today` → held.
- _present_due (TC-5572): `in 1wd`, `▲5wd`, `no due` → held.
- _agenda_when (TC-5572): `▲5wd` → held.
- _rail_cells (TC-5573): `_age_count(stamp 12-04, workdays) == 5`, token `done 5wd ago` / `5wd ago` (unknown stamp → None → no token) → held.

render_setup counters row (TC-5551): staged `calendar`/`workdays`/`workdays_holidays` → `calendar days` / `working days (Mon–Fri)` / `working days, holidays off`. Output: `render_setup counters labels (TC-5551): held 3/3` → held.

Setup keys via pilot (TC-5552/5555/5553/5554):
```
space cycles calendar→workdays→workdays_holidays→calendar   # held
enter cycles the same three in the same order                # held
space once more (workdays) + ctrl+s -> file counters == "workdays"   # held
space (workdays) + esc -> file byte-identical               # held
```
Output: `space cycle (TC-5552) + enter cycle (TC-5555): held`; `save writes counters (TC-5553): held -> workdays`; `esc discards the counter change (TC-5554): held — file byte-identical` → held.

## Law-guard run tail

Command:
`PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_setup_calendar.py tests/test_setup_calendar_app.py tests/test_setup_help.py tests/test_view_survival.py tests/test_keymap.py tests/test_english.py tests/test_markup_census.py tests/test_markup_sites.py tests/test_perf_floor.py tests/test_kanban_readable.py tests/test_gantt.py tests/test_band_shed.py tests/test_present_milestone_row.py`

```
E         Left contains 1 more item:
E         {'counters': 'calendar'}
tests/test_setup_calendar_app.py:176: AssertionError
...
>       assert _due_fact(TODAY, TODAY) == ("due today", "soon")
E       TypeError: _due_fact() missing 2 required positional arguments: 'board' and 'project_id'
tests/test_kanban_readable.py:288: TypeError
=========================== short test summary info ============================
FAILED tests/test_setup_calendar_app.py::test_AT_5402_edit_and_save_writes_the_file
FAILED tests/test_kanban_readable.py::test_TC_306_each_project_is_named_once_by_a_band_rule
2 failed, 471 passed in 189.29s (0:03:09)
```

Both failures are the two tests pinning the pre-incC2 behavior listed above (not defects). Extra coverage confirming byte-identity in calendar mode: `tests/test_chainmap.py tests/test_people_view.py tests/test_agenda.py tests/test_all_agenda.py tests/test_present_views.py tests/test_present.py` → `111 passed`.

Changed files: `taskboard/models.py`, `taskboard/views.py`, `taskboard/app.py` (git state untouched — no commit/add).
