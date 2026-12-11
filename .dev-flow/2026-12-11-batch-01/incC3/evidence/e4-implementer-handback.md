All four source files are changed and verified. Hand-back below.

## Deviations from the graph

- ProjectModal.__init__ signature: graph pins `board_hint: str` (required); I wrote `board_hint: str | None = None`. Reason: `test_modal_keys.py` (a law-guard test I may not edit) constructs `ProjectModal()` with no args, so the param needs a default. Both production callers (`ProjectPicker.action_edit`, `action_add_project`) pass `board_hint` per the graph; behavior is unchanged.

No other deviations. `_country_calendar` is `@lru_cache`d (the graph leaves memoisation to the implementer, R-E1-13/R-E1-30); the gantt slot tone ("mut" code / "dim" `·`) is a rendering choice the graph does not pin.

## Examples of my nodes — all held

Commands run from the worktree root, interpreter `/home/javierg/github/taskboard/.venv/bin/python`, `HOME` pointed at a temp dir, `PYTHONDONTWRITEBYTECODE=1`. `taskboard.__file__` = `/home/javierg/github/taskboard-wt/c3-impl/taskboard/__init__.py`.

G1 (models): `PYTHONPATH=$PWD python scratch/verify_c3_g1.py` — 28/28 held. Covers country_code (TC-5601/2/3: `"IN"`→IN, `"JP"`→None, `7`, `["IN"]`, `{"k":1}`, `true`, `null`, `"in"`, `"IN\x00"`, `""`, `"I"*1_000_000` → None), task_calendar/project_calendar resolution (TC-5611/2: IN task→01-26 off; DE project→12-26 holiday; board→working), country-calendar content (TC-5613), board add-not-applied (TC-5614), effective_country (TC-5641), calendar_names order + "no national holidays" (TC-5623).

G2 (modals + app): `PYTHONPATH=$PWD python scratch/verify_c3_g2.py` — 15/15 held. TaskModal options `Default, Mexico, United States, Germany, India, Czech Republic`, preselect IN / `Default` on unknown, live hint on `#f-project` change (LLR-5423.7), `_save` returns `IN`/`None`; ProjectModal options `Board, …`, `board_hint`, preselect, `_save` returns `DE`/`None`.

G3 (views, moves): `PYTHONPATH=$PWD python scratch/verify_c3_g3.py` — 10/10 held. `+` on IN task 2027-01-25 → 01-27, no-country → 01-26 (TC-5651); cascade `together` A→01-25, B(IN)→01-27 (AT-5424); slot `IN ` / `·  ` and no slot with no country (TC-5641/2); per-row shading `{5,6,8}` vs board `{0,5,6}` (TC-5643).

## Law-guard run

`PYTHONDONTWRITEBYTECODE=1 /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_setup_calendar.py tests/test_counters.py tests/test_counters_app.py tests/test_cascade.py tests/test_cascade_app.py tests/test_working_days_app.py tests/test_holidays_app.py tests/test_gantt_polish.py tests/test_modal_keys.py tests/test_app.py tests/test_view_survival.py tests/test_keymap.py tests/test_english.py tests/test_markup_census.py tests/test_markup_sites.py tests/test_perf_floor.py tests/test_kanban_readable.py tests/test_gantt.py tests/test_band_shed.py tests/test_present_milestone_row.py`

```
................................................................ [ 94%]
...........................................                       [100%]
761 passed, 2 skipped in 326.84s (0:05:26)
```

## Finding (not in the law-guard list)

`tests/test_edit_window.py` (16 failed, 21 passed) pins the pre-incC3 task dialog. The failures are the direct, mandated consequence of LLR-5423.1 (a `Team` select added after the project select): the tab-order test (`f-team` now in the walk), the chip-reachability sweep, and the 80x24 notes-room minimum. I did not edit it (it's the test group's file); the requirement changes that dialog shape.

Files changed (git status, no commit): `taskboard/models.py`, `taskboard/modals.py`, `taskboard/app.py`, `taskboard/views.py` (+168/−23). No other file touched.
