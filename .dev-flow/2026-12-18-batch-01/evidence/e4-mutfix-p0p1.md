# E4 mutfix pass, P0 (notice tray) and P1 (Plan engine), batch 2026-12-18-batch-01

R-E4-B8-20. Worktree `mutfix-p01` (branch `e4/mutfix-p01` from `feat/ux-a-batch8-plan` ce919ea).

**Tooling** (beside this file):
- `e4_mutfix_p0p1.py`, which imports `e4_mutants_p0p1.py` unchanged: its `MUTANTS` anchors,
  `prepare` and `run_one`;
- `probe_5808_3.py` and `probe_5807_1.py`.

**How each RED/GREEN run works.**
- The mutant is applied with the first-pass runner's exact anchor, in a scratch tree under
  `/tmp/e4mutfix`.
- `HOME` is a fresh temp dir, and the interpreter is
  `/home/javierg/github/taskboard/.venv/bin/python`.
- The pristine file is put back after each run.
- The runs pasted here are the last ones, on the final tree.

The raw re-run verdicts are in `e4-mutfix-p0p1.json`. The first pass is kept as it was, and its
table gets a "Re-run" section in `e4-mutants-p0p1.md`.

## Result

| survivor | choice | files | re-run |
|---|---|---|---|
| LLR-5826.1 | (a) test | `tests/test_plan_schedule.py` | KILLED |
| LLR-5813.2a | (a) test | `tests/test_tray_app.py` | KILLED |
| LLR-5803.7 | (a) test | `tests/test_tray_app.py` | KILLED |
| LLR-5803.1d | (a) test | `tests/test_tray_app.py` | KILLED |
| LLR-5804.3c | (a) test | `tests/test_tray_app.py` | KILLED |
| LLR-5806.2 | (a) test | `tests/test_tray_model.py` | KILLED |
| LLR-5806.4b | (a) test | `tests/test_tray_app.py` | KILLED |
| LLR-5807.1 | (c) dead guard removed | `taskboard/app.py` (`_open_board`) | ANCHOR-MISSING (code gone) |
| LLR-5808.3 | (b) equivalent | — (probe `probe_5808_3.py`) | SURVIVED (equivalent) |
| n/a LLR-5804.3a | re-checked: approximated | — | KILLED by the shipped TC-6625 |
| n/a LLR-5813.2c | re-checked: runs on windows-latest | — | n/a on Linux |

Seven new tests (15 nodes) and one product edit (the guard line removed, its comment
rewritten). No assertion was weakened and no law guard was edited.

Three first-pass analyses were wrong, and the tests prove it:
- **LLR-5826.1** was called "probable equivalent". The search window shows the difference.
- **LLR-5803.7** and **LLR-5804.3c** were said to change nothing measurable. They change cells
  that the tests did not measure: the off-main screens, and the key bar.

---

## (a) LLR-5826.1: `limit = deadline` (use the deadline as it is)

**Why it survived.** The fit test compares the working-day ends of the stages with the limit.
`short` counts the working days after the limit. Neither can tell a Saturday deadline from its
Friday. The mutant changes only `latest`:
- `dates.add_workdays(Sat, -k)` is `add_workdays(Fri, -(k-1))`, so the latest start that ignores
  the slots comes one working day later.
- The bisection takes that back inside the window. The difference shows only when the
  520-working-day search window (R-E3-B8-6) reaches its cap. The window then starts one day
  later and loses its first day.

**Test.** `test_plan_schedule.py::test_tc_6748_the_search_window_counts_back_from_the_limit`
lays a 2-day solo `QA` by Sat 2029-06-16. A busy slot runs from 2027-06-07, so only the first
day of the window from the true limit (2027-06-03) fits:
- the expected result is `fits` True, `latest_start` 2027-06-03, and QA on 2027-06-03..04;
- the mutant falls back to TODAY.

```
== LLR-5826.1 pristine (taskboard/plan.py)
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_plan_schedule.py -k TC_6748
4 passed, 56 deselected in 0.53s
exit 0
== LLR-5826.1 mutant applied: use the deadline as it is
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_plan_schedule.py -k TC_6748
E   AssertionError: assert (True, '2026-12-18', 0) == (True, '2027-06-03', 0)
      At index 1 diff: '2026-12-18' != '2027-06-03'
FAILED tests/test_plan_schedule.py::test_tc_6748_the_search_window_counts_back_from_the_limit
1 failed, 3 passed, 56 deselected in 0.53s
exit 1
== LLR-5826.1: pristine exit 0 (GREEN), mutant exit 1 (RED)
```

## (a) LLR-5813.2a: look the board up by name

**Why it survived.** In the fixture, every registry name equals the board name on its rows, and
no case renames a board.

**Test.** `test_tray_app.py::test_TC_6671_LLR_5813_2_board_found_by_path_not_name`. The `11:15`
outcome on Desarrollo is recorded. From Comercial, with the panel open on that row, the
registry is changed and then `↵` is pressed:
- `renamed`: Desarrollo's entry gets a new name (same file). The jump must still find it by its
  path and select Pruebas de carga.
- `name_taken`: Desarrollo leaves the registry and Operación takes its name. The jump must refuse
  (`jump.refusals.unregistered`, name Desarrollo) and Comercial stays open.

The mutant refuses the first case and opens Operación in the second.

```
== LLR-5813.2a pristine (taskboard/app.py)
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_tray_app.py -k TC_6671
SKIPPED [1] tests/test_tray_app.py:3486: Windows paths compare without regard to case; POSIX compares by case, as its file system does (runs on windows-latest)
4 passed, 1 skipped, 231 deselected in 8.93s
exit 0
== LLR-5813.2a mutant applied: look the board up by name
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_tray_app.py -k TC_6671
E   AssertionError: assert PosixPath('<tmp>/test_TC_6671_LLR_5813_2_board_0/boards/comercial.json') == PosixPath('<tmp>/test_TC_6671_LLR_5813_2_board_0/boards/desarrol...
E   AssertionError: ('No longer on Desarrollo: Pruebas de carga moved to Integración', 'Notices', 'warning')
      At index 0 diff: 'No longer on Desarrollo: Pruebas de carga moved to Integración' != 'Desarrollo is no longer one of your boards. Nothing was opened.'
FAILED tests/test_tray_app.py::test_TC_6671_LLR_5813_2_board_found_by_path_not_name[renamed]
FAILED tests/test_tray_app.py::test_TC_6671_LLR_5813_2_board_found_by_path_not_name[name_taken]
SKIPPED [1] tests/test_tray_app.py:3486: Windows paths compare without regard to case; POSIX compares by case, as its file system does (runs on windows-latest)
2 failed, 2 passed, 1 skipped, 231 deselected in 9.06s
exit 1
== LLR-5813.2a: pristine exit 0 (GREEN), mutant exit 1 (RED)
```

## (a) LLR-5803.7: the toast docked in the default layer

**Why it survived.** On the main screen the toast is a 1-row dock with a 2-row bottom margin, so
it spans 3 rows. It lies inside the 3-row bottom dock of `#statusbar`. Textual shrinks a layer's
layout region by the largest dock on each edge, so the default-layer dock takes nothing from the
board, and TC-6619 only measured the main screen. On a screen with no 3-row bottom dock, the
toast sits on the last row. There a default-layer dock takes that row from the screen's layout,
and the dialog moves. LLR-5803.7 holds "every other cell of the screen" on every screen.

**Test.** `test_tray_app.py::test_TC_6619_LLR_5803_7_nothing_else_moves_off_main[modal|home|task_form × 80x24|196x62]`.
With the toast row showing, every row of the screen on top matches the frame with no notice,
except for two allowed differences:
- the toast's own row left of the toast;
- the main screen's `#counter` cells, which show behind `ProjectModal` and change by design
  (LLR-5804.5, as in the main-screen case).

The mutant breaks it on the modal and the task form. The home does not move under the mutant;
its cases stay as regression cover.

```
== LLR-5803.7 pristine (taskboard/tray.py)
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_tray_app.py -k TC_6619
8 passed, 228 deselected in 7.28s
exit 0
== LLR-5803.7 mutant applied: mount the toast docked in the default layer
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_tray_app.py -k TC_6619
E   AssertionError: assert [' Desarrollo...+21d ▸ ', ...] == [' Desarrollo...+21d ▸ ', ...]
      At index 8 diff: ' │ ▊ Manu│  ▊  project name                                      ▎▇▇  │         ' != ' │ ▊ Manu│  ▊  project name                              ...
E   AssertionError: assert [' Desarrollo...+21d ▸ ', ...] == [' Desarrollo...+21d ▸ ', ...]
      At index 9 diff: ' │                                                                 │  ▊▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▎    │              ...
E   AssertionError: assert ['───────────...el     ', ...] == ['───────────...el     ', ...]
      At index 16 diff: ' ▊▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▎ ▊▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▎ ' != ' ▊                                     ▎ ▊              ...
E   AssertionError: assert ['───────────...       ', ...] == ['───────────...       ', ...]
      At index 54 diff: ' ▊▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▎ ▊▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁...
FAILED tests/test_tray_app.py::test_TC_6619_LLR_5803_7_nothing_else_moves_off_main[modal-80x24]
FAILED tests/test_tray_app.py::test_TC_6619_LLR_5803_7_nothing_else_moves_off_main[modal-196x62]
FAILED tests/test_tray_app.py::test_TC_6619_LLR_5803_7_nothing_else_moves_off_main[task_form-80x24]
FAILED tests/test_tray_app.py::test_TC_6619_LLR_5803_7_nothing_else_moves_off_main[task_form-196x62]
4 failed, 4 passed, 228 deselected in 7.39s
exit 1
== LLR-5803.7: pristine exit 0 (GREEN), mutant exit 1 (RED)
```

## (a) LLR-5803.1d: keep the toast across a resize

**Why it survived.** TC-6613's only resize goes from 196 to 80 columns. A toast row kept from
196 columns has a left margin of about 130 cells, which pushes it off an 80-column screen. The
clock row then looks plain whether the row ended or not.

**Test.** `test_tray_app.py::test_TC_6613_LLR_5803_1_any_resize_ends_the_row[wider|shorter]`:
- `wider` (80×24 → 196×62): a kept row would sit mid-row;
- `shorter` (196×62 → 196×40, same width): a kept row would still end the clock row.

In both cases the clock row after the resize must equal `clock.plain`, and the notice must still
be in the tray.

```
== LLR-5803.1d pristine (taskboard/tray.py)
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_tray_app.py -k TC_6613
19 passed, 217 deselected in 14.64s
exit 0
== LLR-5803.1d mutant applied: keep the toast across a resize
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_tray_app.py -k TC_6613
E   AssertionError: assert '  12:34:56 ·...             ' == '  12:34:56 ·...             '
E   AssertionError: assert '  12:34:56 ·...s on it  · y ' == '  12:34:56 ·...             '
FAILED tests/test_tray_app.py::test_TC_6613_LLR_5803_1_any_resize_ends_the_row[wider]
FAILED tests/test_tray_app.py::test_TC_6613_LLR_5803_1_any_resize_ends_the_row[shorter]
2 failed, 17 passed, 217 deselected in 14.55s
exit 1
== LLR-5803.1d: pristine exit 0 (GREEN), mutant exit 1 (RED)
```

## (a) LLR-5804.3c: give the counter its own row (`StatusRow { height: 2 }`)

**Why it survived.** `#statusbar` has a fixed height of 3, so it absorbs the taller status row and
the board keeps `H − 3` rows. What is lost is the key bar, which is pushed out of the statusbar.
TC-6625 and TC-6627 never looked at it.

**Test.** `test_tray_app.py::test_TC_6627_LLR_5804_3_each_row_its_own[196x62|80x24]`. With the
counter showing, each of the three statusbar rows is one row of its own:
- `#ribbon` on `H − 3`;
- `#statusrow` on `H − 2`;
- `#keybar` on `H − 1`, with its keys painted there.

Each region must be `(0, y, W, 1)`.

```
== LLR-5804.3c pristine (taskboard/ribbon.py)
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_tray_app.py -k TC_6625 or TC_6627
17 passed, 219 deselected in 13.95s
exit 0
== LLR-5804.3c mutant applied: give the counter its own row
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_tray_app.py -k TC_6625 or TC_6627
E   AssertionError: ('#statusrow', Region(x=0, y=60, width=196, height=2))
      At index 3 diff: 2 != 1
E   AssertionError: ('#statusrow', Region(x=0, y=22, width=80, height=2))
      At index 3 diff: 2 != 1
FAILED tests/test_tray_app.py::test_TC_6627_LLR_5804_3_each_row_its_own[196x62]
FAILED tests/test_tray_app.py::test_TC_6627_LLR_5804_3_each_row_its_own[80x24]
2 failed, 15 passed, 219 deselected in 14.07s
exit 1
== LLR-5804.3c: pristine exit 0 (GREEN), mutant exit 1 (RED)
```

## (a) LLR-5806.2: list a roadblock due tomorrow

**Why it survived.** This was a fixture gap. The fixture has no open roadblock whose follow-up
date is something other than TODAY and that is not silent.

**Test.** `test_tray_model.py::test_TC_6635_LLR_5806_2_only_today_is_due` (pure, `live_groups`).
It adds two roadblocks to a copy of Portal Acme:
- one with its follow-up due tomorrow (2026-12-19);
- one whose follow-up date has passed (2026-12-15) but has a note written since (2026-12-17), so
  it is not silent either.

G2 must stay `live.due_today` (`e3` alone) and G1 `live.silent`. The mutant adds both rows to G2.

```
== LLR-5806.2 pristine (taskboard/tray.py)
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_tray_model.py tests/test_tray_app.py -k TC_6635
3 passed, 258 deselected in 2.52s
exit 0
== LLR-5806.2 mutant applied: list a roadblock due tomorrow
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_tray_model.py tests/test_tray_app.py -k TC_6635
E   AssertionError: assert [{'board': 'D...-noted', ...}] == [{'board': 'D...': 'e3', ...}]
FAILED tests/test_tray_model.py::test_TC_6635_LLR_5806_2_only_today_is_due - ...
1 failed, 2 passed, 258 deselected in 2.46s
exit 1
== LLR-5806.2: pristine exit 0 (GREEN), mutant exit 1 (RED)
```

## (a) LLR-5806.4b: no full read after a board switch

**Why it survived.** After a switch, `refresh_view` recounts the open board from memory
(LLR-5806.5). Every other lane keeps its last read. With no change on disk, the live groups after
the switch are the same either way.

**Test.** `test_tray_app.py::test_TC_6637_LLR_5806_4_switch_rereads`:
- Comercial is edited on disk after the start: a silent roadblock is added to Campaña Q4;
- then `B` → Operación, and no `y` is pressed;
- the counter must read `▲ 4` (the start said `▲ 3`), and the live groups must list the new
  roadblock.

The mutant stays at `▲ 3`.

```
== LLR-5806.4b pristine (taskboard/app.py)
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_tray_app.py -k TC_6637
10 passed, 226 deselected in 7.87s
exit 0
== LLR-5806.4b mutant applied: read only at start (no read after a board switch)
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_tray_app.py -k TC_6637
E   AssertionError: assert '▲ 3 without ...up  y notices' == '▲ 4 without ...up  y notices'
FAILED tests/test_tray_app.py::test_TC_6637_LLR_5806_4_switch_rereads - Asser...
1 failed, 9 passed, 226 deselected in 7.85s
exit 1
== LLR-5806.4b: pristine exit 0 (GREEN), mutant exit 1 (RED)
```

## (c) LLR-5807.1: the `BoardsHome` guard in `_open_board` is dead and has been removed

**Claim.** When `_open_board` reaches the follow-up notice, no `BoardsHome` is on the screen
stack. The guard `if not any(isinstance(sc, BoardsHome) …)` was therefore always true. These
are all the ways a start is reached:
- **At mount with the home.** `on_mount` pushes the home, runs only `_mount_board` (HD-1), and
  returns. `_open_board` is not called.
- **At mount without the home.** No home has been pushed.
- **`BoardsHome.action_open`, `action_back` and `_created`.** These pop the home first, then call
  `switch_board` or `_open_board`. `pop_screen` takes the screen off the stack synchronously
  (`textual/app.py:3109`). A `BoardForm` result callback runs through `call_next`, after the
  form has been popped (`textual/screen.py:143`, `:2066`). The home is the top screen there,
  because `boards` is refused while `len(screen_stack) > 1`, so it is pushed only at index 1.
- **`open_on_board`** pops every screen down to the main one first.
- **The tray jump** runs only on the main screen.

**Probe.** A pytest plugin (`probe_5807_1.py` beside this file, run with
`PYTHONPATH=<evidence> pytest -p probe_5807_1 …`) wraps `_offer_milestones`, which is the
call just before the guard. At that point it records whether a `BoardsHome` is on the stack. It
ran over `test_home_deferred_start`, `test_boards_home`, `test_boards_forms`,
`test_followup_notice`, `test_all_agenda`, `test_added_list`, `test_boards_inaccessible`,
`test_boards_backlog_round`, `test_startup_backdrop` and `test_tray_app` (417 tests):

```
PROBE-5807.1 guard reached 345x; BoardsHome on the stack 0x []
E   assert [] == [datetime.dat...0, 20, 9, 30)]
FAILED tests/test_boards_backlog_round.py::test_TC_2409_the_markers - assert ...
1 failed, 415 passed, 1 skipped in 331.37s (0:05:31)
```

The 345 reaches recorded 0 with the home on the stack. The one failure is
`test_boards_backlog_round::test_TC_2409_the_markers`. It is pre-existing and unrelated: it also
fails on the untouched tree without the probe. It upper-cases a path and expects a
case-insensitive match, which only Windows gives. It is not part of this pass's battery.

**Removal.** The edit is to `taskboard/app.py` `_open_board`: the guard line goes, the call
stays, and the comment now says why no guard is needed. The requirement still holds, because
"never under the home" is guaranteed by where a start can run (HD-1 defers it, and every way off
the home pops it first), not by this test. The requirement's tests pass after the removal
(TC-6639..6642, TC-6422/6423/6455 and the home-deferred start):

```
$ pytest tests/test_tray_app.py tests/test_followup_notice.py tests/test_home_deferred_start.py \
    -k "TC_6639 or TC_6640 or TC_6641 or TC_6642 or TC_6422 or TC_6423 or TC_6455 or home or AT_5807"
23 passed, 228 deselected in 15.61s
```

The same files also pass in full in the battery below. The first-pass mutant's anchor no longer
matches, so the re-run reports ANCHOR-MISSING. The product now runs exactly what that mutant
wrote.

## (b) LLR-5808.3: bind `y` with priority — equivalent

**Why no behaviour can differ.**
1. Textual's `run_action` calls `check_action` before it dispatches, and returns False when that
   refuses (`textual/app.py:4245`). In that case `_check_bindings` goes on to the next binding
   (`:3986`), and then to the focused widget. A priority binding whose `check_action` is False
   therefore consumes nothing.
2. `TaskboardApp.check_action("tray")` is False in exactly the places where LLR-5808.3 leaves
   `y` to someone else: a screen pushed (`len(screen_stack) != 1`) or a one-line strip open
   (`_when_strip`, which is both the `d` strip and the `a` strip). In those places the modal's
   own priority `y` (`ConfirmModal`, `MoveConfirm`) or the focused `Input` still gets the key.
3. Where `check_action` is True (the main screen, no strip), no widget binds `y` or takes text,
   so the App's action is the only one either way.

The requirement still holds through `check_action` (line 2), whatever the binding's priority.

**Probe.** `probe_5808_3.py` runs on the pristine tree and on the mutant. It covers:
- in all ten views, every focusable widget of the main screen focused: does `y` open the panel,
  and does a second `y` close it?
- the `y` owners on the main screen;
- the `d` and `a` strips;
- `e` (TaskModal) and `?`.

The PROBE lines are identical on both trees (pristine shown):

```
== LLR-5808.3 probe on the pristine tree: exit 0
PROBE view swimlanes: main-screen y owners []; 2 focusable
PROBE   view swimlanes focus no focus: y opens True, y again closes True, top Screen
PROBE   view swimlanes focus Viewport#viewport: y opens True, y again closes True, top Screen
PROBE   view swimlanes focus BoardView#board: y opens True, y again closes True, top Screen
PROBE view agenda: main-screen y owners []; 2 focusable
PROBE   view agenda focus no focus: y opens True, y again closes True, top Screen
PROBE   view agenda focus Viewport#viewport: y opens True, y again closes True, top Screen
PROBE   view agenda focus BoardView#board: y opens True, y again closes True, top Screen
PROBE view gantt: main-screen y owners []; 2 focusable
PROBE   view gantt focus no focus: y opens True, y again closes True, top Screen
PROBE   view gantt focus Viewport#viewport: y opens True, y again closes True, top Screen
PROBE   view gantt focus BoardView#board: y opens True, y again closes True, top Screen
PROBE view kanban: main-screen y owners []; 2 focusable
PROBE   view kanban focus no focus: y opens True, y again closes True, top Screen
PROBE   view kanban focus Viewport#viewport: y opens True, y again closes True, top Screen
PROBE   view kanban focus BoardView#board: y opens True, y again closes True, top Screen
PROBE view focus: main-screen y owners []; 2 focusable
PROBE   view focus focus no focus: y opens True, y again closes True, top Screen
PROBE   view focus focus Viewport#viewport: y opens True, y again closes True, top Screen
PROBE   view focus focus BoardView#board: y opens True, y again closes True, top Screen
PROBE view chainmap: main-screen y owners []; 2 focusable
PROBE   view chainmap focus no focus: y opens True, y again closes True, top Screen
PROBE   view chainmap focus Viewport#viewport: y opens True, y again closes True, top Screen
PROBE   view chainmap focus BoardView#board: y opens True, y again closes True, top Screen
PROBE view flow: main-screen y owners []; 2 focusable
PROBE   view flow focus no focus: y opens True, y again closes True, top Screen
PROBE   view flow focus Viewport#viewport: y opens True, y again closes True, top Screen
PROBE   view flow focus BoardView#board: y opens True, y again closes True, top Screen
PROBE view standup: main-screen y owners []; 2 focusable
PROBE   view standup focus no focus: y opens True, y again closes True, top Screen
PROBE   view standup focus Viewport#viewport: y opens True, y again closes True, top Screen
PROBE   view standup focus BoardView#board: y opens True, y again closes True, top Screen
PROBE view people: main-screen y owners []; 2 focusable
PROBE   view people focus no focus: y opens True, y again closes True, top Screen
PROBE   view people focus Viewport#viewport: y opens True, y again closes True, top Screen
PROBE   view people focus BoardView#board: y opens True, y again closes True, top Screen
PROBE view setup: main-screen y owners []; 2 focusable
PROBE   view setup focus no focus: y opens True, y again closes True, top Screen
PROBE   view setup focus Viewport#viewport: y opens True, y again closes True, top Screen
PROBE   view setup focus BoardView#board: y opens True, y again closes True, top Screen
PROBE strip d: open True; check_action(tray) False; focused WhenStripInput
PROBE strip d: y typed 'y', panel open False
PROBE strip a: open True; check_action(tray) False; focused WhenStripInput
PROBE strip a: y typed 'y', panel open False
PROBE pushed e: top TaskModal; check_action(tray) False
PROBE pushed e: after y top TaskModal, panel open False
PROBE pushed e: after esc top Screen
PROBE pushed question_mark: top HelpModal; check_action(tray) False
PROBE pushed question_mark: after y top HelpModal, panel open False
PROBE pushed question_mark: after esc top Screen
== LLR-5808.3 probe on the mutant tree: exit 0
== LLR-5808.3: PROBE lines IDENTICAL (50 / 50)
```

The mutant is still pinned in structure: LLR-5808.4's test asserts `priority is False`
(TC-6646), and it goes RED with this mutant:

```
== LLR-5808.3 pristine (taskboard/keymap.py)
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_tray_keys.py -k TC_6646_LLR_5808_4_keymap_row
1 passed, 17 deselected in 0.49s
exit 0
== LLR-5808.3 mutant applied: bind y with priority
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_tray_keys.py -k TC_6646_LLR_5808_4_keymap_row
E   AssertionError: assert (True is False)
FAILED tests/test_tray_keys.py::test_TC_6646_LLR_5808_4_keymap_row - Assertio...
1 failed, 17 deselected in 0.49s
exit 1
== LLR-5808.3: pristine exit 0 (GREEN), mutant exit 1 (RED)
```

## The two n/a rows, re-checked

- **LLR-5804.3a (structural).** The NC's observable half ("its render ends `y notices`") turns
  out to have a minimal edit. In `StatusLine._paint`, `#statusline` paints the counter text after
  the outcome (`EXTRA` in `e4_mutfix_p0p1.py`). This is not the full merge of the two widgets.
  The shipped TC-6625 kills it, with no new test:

```
== LLR-5804.3a pristine (taskboard/ribbon.py)
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_tray_app.py -k TC_6625
13 passed, 223 deselected in 10.65s
exit 0
== LLR-5804.3a mutant applied: paint the counter inside #statusline (TC-6625) — approximated: #statusline paints the counter text after the outcome
$ pytest -p no:cacheprovider -q --tb=line -rfs tests/test_tray_app.py -k TC_6625
E   AssertionError: assert 'Pruebas de c...ew  y notices' == 'Pruebas de c...ción · u undo'
E   AssertionError: assert 'Pruebas de c...do  ▲3 · 4  y' == 'Pruebas de c...ción · u undo'
FAILED tests/test_tray_app.py::test_TC_6625_LLR_5804_3_status_line[196] - Ass...
FAILED tests/test_tray_app.py::test_TC_6625_LLR_5804_3_status_line[194] - Ass...
FAILED tests/test_tray_app.py::test_TC_6625_LLR_5804_3_status_line[120] - Ass...
FAILED tests/test_tray_app.py::test_TC_6625_LLR_5804_3_status_line[118] - Ass...
FAILED tests/test_tray_app.py::test_TC_6625_LLR_5804_3_status_line[80] - Asse...
FAILED tests/test_tray_app.py::test_TC_6625_LLR_5804_3_statusline_keeps_its_text[196]
FAILED tests/test_tray_app.py::test_TC_6625_LLR_5804_3_statusline_keeps_its_text[194]
FAILED tests/test_tray_app.py::test_TC_6625_LLR_5804_3_statusline_keeps_its_text[120]
FAILED tests/test_tray_app.py::test_TC_6625_LLR_5804_3_statusline_keeps_its_text[118]
FAILED tests/test_tray_app.py::test_TC_6625_LLR_5804_3_statusline_keeps_its_text[80]
10 failed, 3 passed, 223 deselected in 10.65s
exit 1
== LLR-5804.3a: pristine exit 0 (GREEN), mutant exit 1 (RED)
```

- **LLR-5813.2c (Windows-only).** Its killer, `test_TC_6671_LLR_5813_2_windows_path_case`, runs
  on windows-latest:
  - `.github/workflows/ci.yml` runs `python -m pytest -q` on `[ubuntu-latest, windows-latest]`,
    with no `-k`, `-m`, `--ignore` or deselect;
  - `tests/conftest.py` and `tests/tray_fixture.py` hold no skip and no OS branch;
  - the test's only skip is `os.name != "nt"`, which is False on Windows;
  - on Linux the test is collected and reported as `SKIPPED` by that marker.

  On Windows the kill is real: `WindowsPath` equality ignores case, and a string comparison does
  not.
  The probe below compares the same two path strings with `PureWindowsPath` (`python -I -c`):

```
PROBE-5813.2c product  Path(e.path) == where   -> True
PROBE-5813.2c mutant   str(e.path) == target   -> False
```

  It stays n/a here: Linux cannot run it. No CI run includes batch 8 yet, so the first
  windows-latest run should show this node as passed, not skipped. Pending item.

## Re-run of the battery (the survivors only)

`e4_mutfix_p0p1.py rerun`: the first-pass runner's own verdict (`run_one`, `-x -k TC_<n>` over
the requirement's test files), on the final tree. LLR-5804.3a is added from the n/a re-check.

```
KILLED         LLR-5826.1      0.8s  test_plan_schedule.py -k 'TC_6748'  test_tc_6748_the_search_window_counts_back_from_the_limit
KILLED         LLR-5803.7      3.1s  test_tray_app.py -k 'TC_6619'  test_TC_6619_LLR_5803_7_nothing_else_moves_off_main[modal-80x24]
KILLED         LLR-5803.1d    14.5s  test_tray_app.py -k 'TC_6613'  test_TC_6613_LLR_5803_1_any_resize_ends_the_row[wider]
KILLED         LLR-5806.2      1.2s  test_tray_model.py test_tray_app.py -k 'TC_6635'  test_TC_6635_LLR_5806_2_only_today_is_due
ANCHOR-MISSING LLR-5807.1        0s    anchor matches 0x: '        if not any(isinstance(sc, BoardsHome) for sc in self.screen_st'
KILLED         LLR-5804.3c     9.8s  test_tray_app.py -k 'TC_6625 or TC_6627'  test_TC_6627_LLR_5804_3_each_row_its_own[196x62]
KILLED         LLR-5806.4b     5.8s  test_tray_app.py -k 'TC_6637'  test_TC_6637_LLR_5806_4_switch_rereads
SURVIVED       LLR-5808.3      8.0s  test_tray_keys.py -k 'TC_6645 or TC_6647'  5 passed, 13 deselected in 7.43s
KILLED         LLR-5813.2a     6.9s  test_tray_app.py -k 'TC_6671'  test_TC_6671_LLR_5813_2_board_found_by_path_not_name[renamed]
KILLED         LLR-5804.3a     1.9s  test_tray_app.py -k 'TC_6625'  test_TC_6625_LLR_5804_3_status_line[196]
```

## GREEN: touched files, the requirement tests of the removal, and the law guards

```
$ pytest tests/test_plan_schedule.py tests/test_tray_model.py tests/test_tray_app.py \
    tests/test_followup_notice.py tests/test_home_deferred_start.py \
    tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py \
    tests/test_colour_budget_app.py tests/test_hygiene.py tests/test_english.py
=========================== short test summary info ============================
SKIPPED [1] tests/test_tray_app.py:3486: Windows paths compare without regard to case; POSIX compares by case, as its file system does (runs on windows-latest)
429 passed, 1 skipped in 425.18s (0:07:05)
```

Not the whole suite.

## Findings for the conductor

1. **Some first-pass NC texts in `incP0/01-requirements.md` describe an effect the mutant does
   not have.** The requirements are not edited here.
   - LLR-5803.1: "keep it across a resize → at 80 the clock row still holds `▌`". The row kept
     there is pushed off-screen. The kill is on a wider or a same-width resize.
   - LLR-5803.7: "the board loses a row". It does not on the main screen; the dialog moves on
     the off-main screens.
   - LLR-5804.3: "give the counter its own row → the board loses a row". It does not; the key
     bar is lost.
   - LLR-5808.3: "bind `y` with priority → `MoveConfirm`'s `y` opens the tray". This is not
     true, because `check_action` gates it. The same claim is in the docstrings of TC-6645 and
     TC-6646.
2. **The case tables (`02-test-cases-P0.md`, `02-test-cases-P1.md`) have no rows for the new
   nodes.** The rows to add at integration are:
   - new rows LLR-5826.1/4, LLR-5813.2/4, LLR-5803.7/3, LLR-5806.2/3 and LLR-5806.4/4;
   - a second node under LLR-5803.1/7 (resize) and under LLR-5804.3/4 (statusbar rows), as the
     docstrings name them.
3. **`test_boards_backlog_round::test_TC_2409_the_markers` fails on Linux on the untouched
   tree.** It is pre-existing and Windows-shaped (a path matched without regard to case). It is
   outside this pass.
