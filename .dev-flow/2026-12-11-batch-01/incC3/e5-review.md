Review complete. One pass, code + security lens, on `f022d5e` (`git diff bb3a9e5 HEAD -- taskboard/ tests/`, 6 files, +1013/−23). No file under `taskboard/` or `tests/` was touched; git state is unchanged.

## Findings

| id | tag | severity | finding | evidence | proposed ruling |
|---|---|---|---|---|---|
| E5-C3-1 | impl | BLOCKER | The `Team` select and its hint, added inside `#task-chips-what`, push `f-phase`, `f-priority` and `f-milestone` out of the task dialog's chip row at every swept width 80…140, and insert `f-team` into the editor's tab order. `TASK_CHIPS_ONE_ROW` (137) was not raised for the two new widgets, so the row's one-row threshold is now wrong. **18 tests that pass on `bb3a9e5` fail on HEAD** (`tests/test_edit_window.py` 16, `tests/test_marks_manager.py` 2). The increment's own 31 tests pass because none of them measures the chip row. | modals.py:906-908 (the two new widgets), modals.py:427 (`TASK_CHIPS_ONE_ROW = 137`), modals.py:900 (the fold comment); tests/test_edit_window.py:159, :180, :208; tests/test_marks_manager.py:154; Run 2 and Run 3 | Raise `TASK_CHIPS_ONE_ROW` by the measured width of the `Team` select + its hint (or move both out of `#task-chips-what`), and update `TAB_ORDER` in `tests/test_edit_window.py` for the inserted `f-team`. Re-run the whole suite: the increment is not GREEN until `test_edit_window.py` and `test_marks_manager.py` pass. |
| E5-C3-2 | impl | MAJOR | The slot condition reads only the UNFOLDED groups' rows, and unfolding is decided inside `gantt_plan` from `body_rows` (the terminal height) and from `selected_id`. LLR-5425.1's clause "so scrolling never toggles the slot (R-E3-10)" is therefore not met: on one unchanged board the slot is absent with the country task's group folded and present once the cursor enters it, and absent again on a shorter terminal. | views.py:3815-3817; views.py:2579-2604 (`gantt_plan` folds by `body_rows` and the selection); Run 4 | Read the condition board-wide over `board.visible_tasks(show_archived)` (the E3 review's own proposal) or over every group's `rows` regardless of `unfolded`, and pin that reading in LLR-5425.1's definition of *drawn*. |
| E5-C3-3 | impl | MAJOR | LLR-5425.5's negative control cannot fail. TC-5645 asserts `"IN Milestone" not in lines[lm["M"]]`, but the lane label is `" " + glyph + " " + title`, so a slot drawn on the lane row reads `IN  ◆ Milestone` and never that substring. The mutant that draws the slot on the lane row (M14) passes all 31 tests while the lane row's label column visibly starts with `IN `. | tests/test_team_country.py:556-557; views.py:3080-3086 (`gantt_lane_label`); Run 5 | Assert on the lane row's label column instead — e.g. `not lines[lm["M"]].lstrip().startswith("IN ")` — or compare the lane row's first `label_w` cells against the base rendering. Re-mark LLR-5425.5 `partial` until then. |
| E5-C3-4 | impl | MAJOR | The project-default branch is unverified. `effective_country` with the project branch removed (M1) and `task_calendar` with the project branch removed (M2) both pass all 31 tests. TC-5611's case (b) uses a DE project on 2027-01-26, which the MX+US board calendar also reads as working, so it cannot tell the project fallback from the board fallback; and no test anywhere has a task with no own country inside a project that HAS one. R-E1-15's "else its project's", I-C3-1's `effective_country` and LLR-5422.1's second alternative are all unproven. | tests/test_team_country.py:197-205 (case b); models.py:2306-2310, 2338-2342; Run 6 | Add an observable case: a task with no own country in a DE project must read 2026-12-26 (Second Day of Christmas) off, and its gantt slot must show `DE`. Re-mark LLR-5422.1 and LLR-5425.1 `partial` until then. |
| E5-C3-5 | impl | MINOR | TC-5642 asserts only `f"·  {title}" not in row`; LLR-5425.2's threshold is "the gantt text equals the base rendering". A slot of any other three cells, or any change to the title's `fit` width, would pass. The row is marked `full`. The implementation itself IS byte-identical (Run 7 proves it), so this is a test-strength gap, not a product defect. | tests/test_team_country.py:490-503; 02-test-cases-C3.md:83 | Compare the frame against the base rendering (or a recorded digest) in addition to the `·  ` check; until then mark LLR-5425.2 `partial`. |
| E5-C3-6 | design-gap | MINOR | `u` does not restore a country changed in the same edit: the undo entry holds only `start_date`/`due_date` per task. Editing a task's country IN and its due 01-22 → 01-25, then `u`, leaves the due at 01-22 with the country still IN — a state whose dates were cascaded under the old calendar. No requirement covers undo of a country. | app.py:4894-4898 (the write), app.py:4005 (the undo entry's fields); Run 8 | Either add `extra["country"]` to the undo entry's fields, or rule that a country change is not undoable and say so in the requirements. |
| E5-C3-7 | impl | MINOR | I-C3-2 pins `ProjectModal(..., board_hint: str)`; the implementation is `board_hint: str \| None = None` with `board_hint or ""`. The deviation is already recorded and accepted in `e4-deviations.md` (`tests/test_modal_keys.py:202` and `tests/test_details_grid.py:97,135,165` build `ProjectModal()` with no hint), and both product callers pass it — I verified no product path reaches the empty hint. `interfaces.md` still reads `str`. | modals.py:1450-1455; interfaces.md:72-73; e4-deviations.md:9-11 | Update `interfaces.md` to `board_hint: str \| None = None`, or make it required and fix the three test call sites. |
| E5-C3-8 | impl | MINOR | `02-test-cases-C3.md` names the test files `tests/test_country_calendar.py` and `tests/test_country_calendar_app.py`; the shipped files are `tests/test_team_country.py` and `tests/test_team_country_app.py`. | 02-test-cases-C3.md:4-7 | Correct the two names. |
| E5-C3-9 | impl | MINOR | The `full`/`partial` column needs four re-marks, all for the reason given above: LLR-5422.1/1-3 → `partial` (E5-C3-4); LLR-5425.1/1-2 → `partial` (the project alternative is untested); LLR-5425.2/1 → `partial` (E5-C3-5); LLR-5425.5/1-2 → `partial` (E5-C3-3). The HLR rows (5421 `partial`, 5422 `partial`, 5423 `partial (.2 via TC-5622)`, 5424 `full`, 5425 `partial (.2/.4/.5)`, 5426 `full`) are consistent with the ATs and stand. AT-5421's claim to cover LLR-5421.4 is in-memory only (`task.extra`), not the file round-trip the threshold names; TC-5604 covers the two halves separately, so the AT row should drop that claim. | 02-test-cases-C3.md:55-57, :81-83, :91-92, :102; tests/test_team_country_app.py:130 | Re-mark the four rows and drop LLR-5421.4 from the AT-5421 row. |

## Runs

Run 1 — the increment's own tests on the GREEN commit, and the same two files on the base tree `bb3a9e5`:

```
$ /home/javierg/github/taskboard/.venv/bin/python -m pytest tests/test_team_country.py tests/test_team_country_app.py -q
...............................                                          [100%]
31 passed in 10.83s

$ (base tree bb3a9e5, same two files)
24 failed, 2 passed, 5 skipped in 7.43s
```

Run 2 — the whole suite on HEAD, and the 18 failures that are new:

```
$ /home/javierg/github/taskboard/.venv/bin/python -m pytest -q
23 failed, 4647 passed, 39 skipped in 1308.73s (0:21:48)

$ pytest tests/test_boards_backlog_round.py tests/test_edit_window.py tests/test_marks_manager.py \
         tests/test_precommit_gate.py tests/test_present_milestone_row_at.py -q
  HEAD: 23 failed, 74 passed
  BASE:  5 failed, 92 passed

$ comm -23 head_fails.txt base_fails.txt      # new on HEAD, absent on BASE
FAILED tests/test_edit_window.py::test_a_new_task_gets_the_same_room
FAILED tests/test_edit_window.py::test_every_chip_stays_reachable_at_every_width[80]
FAILED tests/test_edit_window.py::test_every_chip_stays_reachable_at_every_width[84]
FAILED tests/test_edit_window.py::test_every_chip_stays_reachable_at_every_width[88]
FAILED tests/test_edit_window.py::test_every_chip_stays_reachable_at_every_width[92]
FAILED tests/test_edit_window.py::test_every_chip_stays_reachable_at_every_width[96]
FAILED tests/test_edit_window.py::test_every_chip_stays_reachable_at_every_width[100]
FAILED tests/test_edit_window.py::test_every_chip_stays_reachable_at_every_width[104]
FAILED tests/test_edit_window.py::test_every_chip_stays_reachable_at_every_width[108]
FAILED tests/test_edit_window.py::test_every_chip_stays_reachable_at_every_width[112]
FAILED tests/test_edit_window.py::test_every_chip_stays_reachable_at_every_width[116]
FAILED tests/test_edit_window.py::test_every_chip_stays_reachable_at_every_width[140]
FAILED tests/test_edit_window.py::test_every_chip_stays_reachable_at_every_width[threshold]
FAILED tests/test_edit_window.py::test_tab_walks_the_editor_and_save_works_from_the_keys[120x36]
FAILED tests/test_edit_window.py::test_tab_walks_the_editor_and_save_works_from_the_keys[80x24]
FAILED tests/test_edit_window.py::test_the_notes_own_the_screen_while_writing[80x24]
FAILED tests/test_marks_manager.py::test_TC_2605_a_markup_looking_class_name_shows_as_typed
FAILED tests/test_marks_manager.py::test_TC_2605_the_editor_mounts_the_class_select_after_milestone
count: base 5, head 23, new 18
```

Run 3 — what those failures say:

```
E  AssertionError: 80 cols: chips clipped ['f-phase', 'f-priority', 'f-milestone']
E  AssertionError: 96 cols: chips clipped ['f-priority', 'f-milestone']
E  AssertionError: 108 cols: chips clipped ['f-milestone']
E  AssertionError: 137 cols: chips clipped ['f-start', 'cal-f-start', 'f-due', 'cal-f-due',
                                           'f-blocked', 'f-archived', 'f-pinned']
E  AssertionError: new-task editor hides ['f-phase', 'f-priority', 'f-milestone']
E  AssertionError: (80, 24): off-screen or clipped while writing: ['f-phase', 'f-priority', 'f-milestone']
E  AssertionError: assert ['f-title', '...riority', ...] == ['f-title', '...lestone', ...]
E      At index 3 diff: 'f-team' != 'f-phase'
E  AssertionError: assert ('Delivery' in '─────... alt+s save   alt+m mark   alt+i image ...')
```

Run 4 — the slot toggles (E5-C3-2). Board: 5 projects × 3 tasks, ONLY `t50` (project P5) holds a country; `render_gantt` at width 68:

```
height= 10 selected=t10: unfolded groups=[0] drawn task rows=['t10']
    country task rows in the unfolded groups: []  -> slot drawn: False
height= 10 selected=t50: unfolded groups=[4] drawn task rows=['t50']
    country task rows in the unfolded groups: ['t50']  -> slot drawn: True
height= 40 selected=t10: unfolded groups=[0,1,2,3,4] drawn task rows=[t10 … t52]
    country task rows in the unfolded groups: ['t50']  -> slot drawn: True
height= 40 selected=t50: unfolded groups=[0,1,2,3,4] drawn task rows=[t10 … t52]
    country task rows in the unfolded groups: ['t50']  -> slot drawn: True
```

Run 5 — LLR-5425.5's negative control cannot fail (E5-C3-3). Same board, milestone member `M` holds IN:

```
HEAD:
  A's row     |  IN Alpha    ┆······┆·◔····┆····  today|
  lane's row  | ◆ Milestone  ┆·◆·Milestone·┆····    ▲7d|
  TC-5645 assertion 1  'IN Alpha' in A's row      -> True
  TC-5645 assertion 2  'IN Milestone' NOT in lane -> True
  lane row's label column starts with a country slot? -> False

M14 mutant (the slot IS drawn on the lane row):
  lane's row  |IN  ◆ Milestone  ┆·◆·Milestone·┆····    ▲7d|
  TC-5645 assertion 2  'IN Milestone' NOT in lane -> True        <-- still passes
  lane row's label column starts with a country slot? -> True
$ pytest tests/test_team_country.py tests/test_team_country_app.py -q   # on M14
31 passed in 11.41s
```

Run 6 — the mutant battery (a fresh scratch copy per mutant; the worktree is never touched):

```
M1  effective_country loses the project's default ......... 31 passed   <-- SURVIVES
M2  task_calendar loses the project's default ............. 31 passed   <-- SURVIVES
M14 the slot drawn on the shared milestone lane row ....... 31 passed   <-- SURVIVES
M3  the reader matches case-insensitively .................  1 failed   (TC-5603)
M4  the slot before the indent (the R-E4-4 regression) ....  3 failed   (TC-5641/5645, AT-5423)
M5  the slot always drawn ...............................   1 failed   (TC-5642)
M6  a country calendar from the board's country set ......   4 failed
M7  project_calendar ignores the project's country .......   1 failed   (TC-5612)
M8  every row keeps the board's shading ...................  2 failed   (TC-5643, AT-5423)
M9  the hint is not live .................................  2 failed   (TC-5627, AT-5421)
M10 calendar_names drops the names ........................  5 failed
M11 saving Default keeps the country .....................   2 failed   (TC-5625, AT-5421)
M12 the project picker loses the country key .............   2 failed   (TC-5634, AT-5422)
M15 the project dialog reuses the task dialog's wording ..   2 failed   (TC-5632, AT-5422)
M16 the task hint shows the code, not the name ...........   3 failed   (TC-5622/5627, AT-5421)
M17 the save stores the display name .....................   2 failed   (TC-5624, AT-5421)
```

Run 7 — byte-identity with no country set anywhere (E5-C3-5's requirement, LLR-5425.2). One script, run against `bb3a9e5` and against HEAD, digesting the plain text AND every style span of the gantt at widths 24/40/60/68/100/118 × heights 0/8/12/30 plus the five other views and the line maps:

```
$ PYTHONPATH=<base> python c3_check_render.py > base_render.json    # exit 0
$ PYTHONPATH=<head> python c3_check_render.py > head_render.json    # exit 0
$ diff base_render.json head_render.json
IDENTICAL: every digest and line map matches        (650 lines of digests)
```

Run 8 — R-E4-4's slot placement and the label column, at all three title sites and every width, plus hostile typed titles:

```
done_rows=False width= 24 label_w= 8:  m | ◆ IN … |  n |  IN N… |  p |  ·  P… |   label cells OK
done_rows=True  width=118 label_w=30:  d |  IN Done task |  m | ◆ 1 milestone ▲1 |  n |  IN Normal task |
   every row's label column is exactly label_w at widths 24/40/60/68/100/118 (OK)

typed titles with the slot ON — row width and label cells (HEAD and BASE identical):
  width= 24 w= 24 label_w= 8: row widths=[24] label cells=[8]  OK
  width= 40 w= 40 label_w=13: row widths=[40] label cells=[13] OK
  width= 68 w= 68 label_w=20: row widths=[68] label cells=[20] OK
  width=118 w=118 label_w=30: row widths=[118] label cells=[30] OK
  (titles: 日本語のタイトル, emoji 🚀🎉 title, [red]not markup[/red], back\slash [bracket,
   tail\, combining ééé, tab\tinside, an over-long title, and the empty title)

$ (undo probe, E5-C3-6)
  after the edit : due=2027-01-25 country='IN'
  after one `u`  : due=2027-01-22 country='IN'
  the undo restored the date but NOT the country: True
```

Run 9 — hostile board content through the real loader, the readers and the renderer:

```
country_code, never raises, O(1) on the huge string:
  7 -> None  ['IN'] -> None  {'k': 1} -> None  True -> None  None -> None
  'in' -> None  'IN\x00' -> None  '' -> None  'I'*1_000_000 -> None (2.0 us)
  'IN\x1b[31mRED' -> None  'IN\n' -> None  ' IN' -> None  'IN ' -> None  'IN' -> 'IN'
  ['IN']*100_000 -> None  {'country': 'IN'} -> None  1.5 -> None  b'IN' -> None

a board FILE whose projects and tasks carry those values loads and renders:
  loaded: 5 projects, 7 tasks; every hostile value kept verbatim in `extra`
  effective country: None for all six hostile tasks, 'IN' for the valid one
  gantt rendered: 30 lines, no raise
  escape/control/hostile text in the frame: NONE
    t1 |  ·  A |   t3 |  ·  C |   t5 |  ·  E |   t7 |  IN G |

calendar_names on hostile settings:
  normal -> 'Mexico + United States'      none on -> 'no national holidays'
  no calendar key -> 'Mexico + United States'   calendar not a dict -> 'Mexico + United States'
  countries not a list -> 'Mexico + United States'   countries huge list (1e6) -> 'India'
  countries junk -> 'India'               countries control chars -> 'no national holidays'
  wrong order ['US','MX','IN'] -> 'Mexico + United States + India'

round-trip: a 1000-char hostile country survives load -> save -> load unchanged;
            a valid code round-trips as 'IN'
```

Run 10 — nothing writes outside the Setup save. Driving the gantt, both dialogs (new task India, new project Germany, edit task Czech Republic, edit project Board) through the pilot over a board file, then reading the file back:

```
settings BEFORE: {"calendar": {"add": ["2027-01-28"], "counters": "calendar",
                               "countries": ["MX","US"], "drop": [], "weekend": [5,6]},
                  "migrations": {"links": 1, "milestones": 1}, "seen_view_renumber_2026_07": true}
settings AFTER : identical
settings unchanged: True
top-level keys unchanged: True ['phases']
  task  A {'country': 'CZ', 'title': 'Alpha'}      <- the edit wrote only the code
  task  2abb4c57 {'country': 'IN', 'title': 'Untitled'}
  proj  P1 {'name': 'P1'}                          <- `Board` removed the key
  proj  1962977e {'country': 'DE', 'title': 'Untitled'}
```

Run 11 — the per-frame cost of the slot condition and the per-row shading, same boards on both trees:

```
                 BASE bb3a9e5        HEAD
  20 proj /  200 tasks:  10.4 ms     11.5 ms
  50 proj /  500 tasks:  14.6 ms     14.8 ms
 100 proj / 1000 tasks:  19.9 ms     20.1 ms
```

Security: no finding in scope. `country_code` is `raw if raw in HOLIDAY_CODES else None` against a 5-tuple, so it never raises on any JSON type and is O(1) on a multi-megabyte string (Run 9); only the five codes ever reach the `holidays` package (`national_holidays` re-filters, dates.py:235). The gantt slot renders `c(code, "mut")` or `c("·", "dim")` — fixed strings, never user text — and the two hints are built from `COUNTRY_NAMES`/`calendar_names` inside `Text` objects, so no markup sink takes a hostile value. `country` is written only from `country_code(self._val("f-team"))` (modals.py:1429, 1543), so no typed text can reach `extra["country"]`; a hostile value already in the file is kept verbatim in `extra` and read as none. A nested `"extra": {"country": …}` is dropped by `_extra_keys` (`extra` is in `_TASK_KEYS`/`_PROJECT_KEYS`), so `task.extra` is always a dict. `calendar_names` is defensive about a non-dict `settings`, and `_calendar_codes` bounds a hostile `countries` list to its first 10 entries. Run 10 shows `settings["calendar"]` is byte-identical after driving every new path — nothing writes outside the Setup `ctrl+s` save.

## verdict: 1 BLOCKER, 3 MAJOR, 5 MINOR

## checks not run

- **A live TUI pilot.** Every dialog/gantt/move check ran through Textual's headless `run_test`; no terminal was driven, so the clipping in E5-C3-1 is measured from the widget geometry, not seen on a screen.
- **The link-mode gantt (`◆ GANTT · LINK`) with a country.** Its frame is `_gantt_frame` (views.py:9562) so it takes the slot; I checked the width arithmetic for `done_rows=False` (Run 8) but did not drive the `/` link mode through the pilot.
- **The search-filtered gantt.** `filtered_board` keeps only the projects of the hit tasks (views.py:4644-4646); by code read the project default survives for every drawn task, but I did not run the `/` query over a board with a project country.
- **The present view (`R`).** By code read it never calls `_gantt_frame`, so LLR-5425.4 holds there; not run.
- **The team-sync path** (`team.json` → board) with a `country` key: `Project.from_dict` is the shared loader so the code lands in `extra`, but no sync run was made.
- **`tests/test_perf_floor.py` as a targeted run.** It is inside the full suite (Run 2) and passed; I did not run it alone with `counters = workdays_holidays` and a country set.
- **The 5 failures that also fail on `bb3a9e5`** (`test_TC_2409_the_markers`, `test_AT_2601_a_class_is_created_and_survives[size0/size1]`, `test_the_hook_wired_in_this_repo_points_at_the_script`, `test_AT_4656_the_x_deck_is_the_base_deck`): pre-existing, outside this increment, not investigated.
- **A second full-suite run for flakiness.** Run 2 is a single pass of 21m48s; the 18 new failures were reproduced deterministically by running the five files on both trees, but the 5 base failures were not re-run.
- **The `holidays` package at any version other than 0.110**, and any platform other than Linux.
