# E4 integration — P0 (notice tray) + P1 (Plan engine), batch 2026-12-18-batch-01

Integrator: E4 (Claude, Opus 5.5), 2026-12-18. Worktree `taskboard-wt/p01-integ`, branch
`integ/p0-p1` at `ecfb236` (= `feat/ux-a-batch8-plan` 36253c4, which holds `main` 81e3829 with PR
#12's README, + the merged `e4/p1-impl`, `e4/p1-test`, `e4/p0-impl`, `e4/p0-test`), plus the
uncommitted integrator edits below. No git command changed state; every run used
`HOME=$(mktemp -d)` and `/home/javierg/github/taskboard/.venv/bin/python` with the worktree as cwd.

**Outcome: GREEN.** No product defect was found: every red was a ruling to apply (R-E4-B8-6,
-7, -8, E3-P0-6), a key-count/keymap re-baseline caused by LLR-5808.4's `y` row, or a test whose
oracle disagreed with a requirement (ruled below, side = test). **No file under `taskboard/` was
changed.** 12 files changed: `README.md` + 11 files under `tests/` (161+/44−); records: the case-table mark of R-E4-B8-10 and this file.

## 1. First run on the integrated tree (before any edit)

| group | result | red |
|---|---|---|
| P1 new (`test_plan_grammar/_ladder/_schedule`, `test_stage_solo`) | 141 passed | — |
| P0 new (`test_tray_app/_keys/_model`) | 18 failed, 246 passed, 1 skipped | listed in §2 |
| P0 re-baselined (`test_followup_notice`, `test_status_line`) | 3 failed, 63 passed | TC-6203, TC-6220, TC-6214 |
| law guards (7 files) | 2 failed, 81 passed | census `TaskboardApp.notify`; README has no `y` |
| `test_help_keys.py` | 9 passed | — |
| status-line readers (22 files, §5) | 6 failed, 706 passed, 1 skipped | AT-607, TC-6175, TC-6412, TC-6124, TC-6119, TC-6135 |
| keymap readers (13 files, §5) | 2 failed, 361 passed, 2 skipped | TC-6453, TC-4321 |

Note: a first launch of the readers group passed no file list (a zsh word-split slip) and so
started the whole suite; it was stopped after about 5 s, in collection, and relaunched with
explicit files. Its partial output was discarded.

## 2. Every fix (file:line after the edit · cause · side · ruling)

### Rulings applied (law guards, re-baselines, README)

| # | file:line | cause | side | ruling |
|---|---|---|---|---|
| 1 | `tests/test_markup_census.py:91-95` | `TaskboardApp.notify` hands the caller's `message`/`markup` to `super().notify` → an unsafe sink in the census (also red TC-6203 in `test_status_line`) | guard | **R-E4-B8-6**: exactly one `EXEMPT` row `("app.py", "TaskboardApp.notify", "notify", "message")`, comment names the ruling |
| 2 | `README.md:286` | `y` is bound but the `## Keys` table lacks it (`test_keymap` README guard; TC-6646) | doc | **R-E3-B8-2 / R-E4-B8-5**, LLR-5808.4: `keys.readme_row` added after the `B` row, verbatim from `examples.json` |
| 3 | `README.md:325`, `README.md:487` | TC-6646 needs `keys.readme_h_row_fix.from` gone from `## Keys` to the end; the same false sentence ("while the toast is up (10 s)") is in the `H` row and in § Presentation (`R`'s deck export, whose `o` window is also 10 s, `app.py:778`) | doc | LLR-5808.4 (`H` row). The § Presentation copy is the same claim about the same 10-s offer; fixed identically. **Flag for the canon fold:** LLR-5808.4 names only the `H` row |
| 4 | `tests/test_tray_app.py:400-406` (AT-5801) | the AST `notify` census is 192 (app.py 155), not 191 (154) | test | **R-E4-B8-6**: re-baselined to the real counts: 154 − 1 (start notice, R-E1-P0-1) + 1 (`super().notify` forward) + 1 (the `Notices` refusal site) = 155; modals.py 37 |
| 5 | `tests/test_tray_app.py:513-516`, `:547-550`, `:633-636` (TC-6609, TC-6610 no-control, AT-5802) | `MarkupError` from Textual's own `Toast.render` (`_toast.py:115`) on `hostile.markup_on_bad` with `markup=True`: the hidden toolkit toast is still laid out | test | **R-E4-B8-7** (backlog B8-1): LLR-5802.3 is scoped to the tray's own rendering, so these three run with `notifications=False` (no toolkit toast rack). Every assertion is unchanged |
| 6 | `tests/test_status_line.py:1161-1180`, `:1220…1326` (TC-6220, 5 branches) | the failed save's warning is a notice → counter `1 new` → the outcome room narrows → the unchanged outcome is re-cut (`…for this m…`) | test | **R-E4-B8-8** (TC-6220): helpers `_outcome_state`/`_same_outcome`: the stored outcome `(text, undo)` is unchanged, the painted text is `format_outcome` at the current room, and while the room is the same the painted text is the same |
| 7 | `tests/test_status_line.py:1384-1393` (TC-6214) | `app_bindings()` gains `y` → 74 rows | test | **R-E4-B8-8** (73 → 74): the post-incS1 snapshot with `keys.new_row` inserted after `S` Standup, and exactly one row more |
| 8 | `tests/test_status_line.py` 7 comment lines (`:86`, `:304`, `:677`, `:701`, `:718`, `:742`, `:1417`) | the P0 tester's re-baselines (TC-6216, 6198, 6199, 6200, 6201, 6215) predate R-E4-B8-8 | comment | **R-E4-B8-8**: each comment now names `E3-P0-5 / R-E4-B8-8`; no assertion changed |
| 9 | `tests/test_cascade_app.py:107-111` (AT-607) | at 118 the ladder measures the room beside the counter and takes the narrower rung (`Offline sync`→`Offline`, `m change`) | test | **R-E4-B8-8** (AT-607): asserts that rung and the line ending ` · m change · u undo` (the formatter cuts nothing) |
| 10 | `tests/when_strip_fixture.py:126-141` (new `p0_cut`); `tests/test_week_shift_app.py:97-99` (TC-6124); `tests/test_when_strip_app.py:391-392` (TC-6119), `:992-993` (TC-6135) | the first outcome's ladder is measured before the `y notices` part shows, and then the formatter cuts the rung (`→ Dec 30 ·…`) | test | **R-E4-B8-8** + its B8-2 bullet (LLR-5804.6's first-outcome edge, MINOR). `p0_cut` = `format_outcome(text, undo, outcome_room(W − 2, #counter cells))`; a line that fits is unchanged (the `W` arm of `_week_arm`) |
| 11 | `tests/test_quick_add.py:1615-1617` (TC-6175) | `len(KEYMAP)` 74 | test | **R-E4-B8-8** (73 → 74) |

### Integrator rulings on findings no ruling names (each: the requirement wins)

| # | file:line | cause | side | ruling |
|---|---|---|---|---|
| 12 | `tests/test_stage_gantt_keys.py:465-468` (TC-6412) | `len(KEYMAP) == MERGED_KEYMAP_LEN + 2` → 74 ≠ 73 | test | Same cause as R-E4-B8-8's key-count bullet (LLR-5808.4 `keymap_len_after` 74) and E3-P0-6 (LLR-5729.2 is scoped to its own tree): `+ 2 + 1`, plus exactly one `y` row |
| 13 | `tests/test_present_entries_keys.py:35-37`, `:95-98`, `:101` (TC-6453) | LLR-5739.1's "no app key added" read on the live seat sees `y` | test | **E3-P0-6** (LLR-5739.1 is scoped to its own increment's tree; batch 7 excluded incG3's keys the same way): `INCP0_KEYS = {"y"}` excluded like `INCG3_KEYS`, **plus** a new assert that the `y` pairs are exactly `{("y", "tray")}` |
| 14 | `tests/test_added_list.py:884-885` (TC-4321) | the `?` global keys gain `y` | test | LLR-5808.4 / E3-P0-19: the pinned list ends `"S", "y"` |
| 15 | `tests/test_tray_app.py:435-439` (AT-5801, "no file is written") | the "after" snapshot was taken after the app exited, when the shipped presence marker `~/.taskboard/open/<hash>-<token>.json` (`boards.announce`, batch 2026-10-20-batch-03) is removed | test | the snapshot is compared inside the session, before exit; the tray still writes nothing |
| 16 | `tests/test_tray_app.py:559-561` (TC-6610) | expected source `Links [2J`; the § Definitions one-line form drops `\r`/`\x1b` (C0) and joins the lines split at `\n` with ` · ` → `Links · [2J` (the oracle's own `one_line`) | test | § Definitions *One-line form* / LLR-5802.4 |
| 17 | `tests/test_tray_app.py:616-620` (TC-6612 ×3) | the panel region is `H − 3` rows (LLR-5809.1); below the visible lines its rows are blank, so `got == visible_cursor_0` fails at 196×62, 194×29, 120×30 | test | LLR-5809.1: the visible lines first, every later row blank, as the tester's own `_a3_assert_painted` |
| 18 | `tests/test_tray_app.py:881-885` (TC-6615 time) | `toast_start_column.<w>` (`W − R(W)`) is the toast room's first column; a row narrower than the room is right-aligned (LLR-5803.1), so at 196/194 `▌` is at 99/97, as the oracle's own `painted_clock_row.<w>` | test | LLR-5803.1/.3 ("at most R(W)"): `▌` at `W − vis(row)` and never left of `toast_start_column`; the time left of it. **Flag for the canon fold:** LLR-5803.3's threshold "the toast's first column is `toast_start_column`" holds only when the row fills the room |
| 19 | `tests/test_tray_app.py:1146-1153` (AT-5803 ×3) | `sum("▌" in r)` counted `ProjectModal`'s own `▐X▌ pinned` toggle as a toast row, and at 118/80 the modal's box covers the main clock row, so the main row was never visible in `modal_ref` (probe: 118 → modal_ref 1 / seen 2; 80 → 0 / 1) | test | LLR-5803.5 / AT-5803 ("across the stack one `▌` row paints"): count toast rows (`▌ <glyph> `, glyphs from `constants`) — exactly 1 in `seen` |
| 20 | `tests/test_tray_app.py:2945-2953` (TC-6666 `a`), `:2996-3004` (TC-6676 `a` ×2) | `a` opens the docked add strip (canon LLR-5661.1, batch 6 incS2), not `TaskModal`; the product does this with the panel open (196: strip 140 wide, panel open) and closes the panel first below 120 (strip `W` wide, focused, `get_widget_at` = the strip's input) — probe `bt-probe` | test | LLR-5811.6 ("as it runs with the panel closed") and LLR-5811.7. **Flag for the canon fold:** LLR-5811.7's threshold "`a` → the panel hidden under the task form" should read "under the add strip" |

### R-E4-B8-9..12, checked

- R-E4-B8-10: `incP0/02-test-cases-P0.md` row LLR-5804.3/3 (`no_counter_line`) is now marked
  `n/a (R-E4-B8-10 …)`; its test is kept (no ruling deletes it) and passes. `]`/`>` with `>`,
  LLR-5803.7 left of `#counter`, the tolerant field reads: accepted as delivered. The `esc` focus
  case (TC-6644/3) already runs in the kanban (`4`, `F`), where `escape` is live.
- R-E4-B8-9: TC-6670 expects the running Python's label (`test_tray_app.py:3242-3261`). Here,
  3.14.10.
- R-E4-B8-11: the P1 tester recorded the LLR-5822.3 control as equivalent (`incP1/evidence/
  e4-tester-oracle-check.txt`). R-E4-B8-12: `plan_fixture.py:476` prints the `TIMING` lines;
  windows-latest is CI's check.
- trace_check was run again after the case-table edit, with the same output as §6.

### E3-P0-19 — `test_help_keys.py`

`help_global` recomputed on the integrated seat (P0 + P1; P2 is not in this integration): global
keys (gantt) `o i p P f c R A N n @ % I S y`; `global_lines` rows by width 36: 9, 56: 5, 60: 4,
96: 3, 192: 2 — the E3 review's "P0" column exactly. `test_help_keys.py` computes its expected
rows from `KEYMAP`, so it passes unchanged (9 passed before and after): **no edit**. The single
re-baseline E3-P0-19 asks for belongs to the P0+P2 seat (width 60: 4 → 5 once `p` changes), at
P2's integration.

## 3. Census counts (R-E4-B8-6)

- `notify` AST census (AT-5801's rule, every `.notify(` call): **app.py 155, modals.py 37, total
  192**, `target=` 0. Composition: shipped 154 − 1 (the start notice R-E1-P0-1 deletes) + 1
  (`super().notify` in the override) + 1 (the tray's `Notices` refusal site). TC-6601's rule
  (shipped calls only): app.py 153, modals.py 37.
- Markup census (`test_markup_census._package_census`): 453 sites (451 sinks, 2 parsers),
  `EXEMPT` 13 rows (12 + R-E4-B8-6's), 0 unsafe sinks outside `EXEMPT`.
- KEYMAP 74 rows, `app_bindings()` 74.

## 4. Skips (none new; all platform or host)

- `test_tray_app.py::test_TC_6671_LLR_5813_2_windows_path_case` — `skipif(os.name != "nt")`
  (E3-P0-14; runs on windows-latest).
- `test_link_migration.py:534` — "only Windows refuses a swap onto a read-only file".
- 2 × `tests/report_browser.py:28` — "could not import 'playwright.sync_api'" (the HTML report's
  browser checks; playwright is not installed on this host).
- Not run here: the Windows-only arms above, and R-E4-B8-12's windows-latest timing (CI).

## 5. Final GREEN run (pasted)

Status-line readers: the 22 files that read `#statusline` outside the P0 tests (a superset of the
17 the E3 review counted; the P0 hand-back's own list was not in the records, so every reader
was run). Keymap readers: the files that pin KEYMAP/global keys/bindings (P0's `y` row), which
the P0 hand-backs did not run.

```
# run F1-p1new 2026-12-18T11:23:37-06:00 tree ecfb236 + working changes
taskboard: /home/javierg/github/taskboard-wt/p01-integ/taskboard/__init__.py
python: 3.14.10
$ python -m pytest -q -p no:cacheprovider tests/test_plan_grammar.py tests/test_plan_ladder.py tests/test_plan_schedule.py tests/test_stage_solo.py
........................................................................ [ 51%]
.....................................................................    [100%]
141 passed in 9.28s
exit=0
```

```
# run F2-p0new 2026-12-18T11:23:37-06:00 tree ecfb236 + working changes
taskboard: /home/javierg/github/taskboard-wt/p01-integ/taskboard/__init__.py
python: 3.14.10
$ python -m pytest -q -p no:cacheprovider tests/test_tray_app.py tests/test_tray_keys.py tests/test_tray_model.py
........................................................................ [ 27%]
........................................................................ [ 54%]
........................................................................ [ 81%]
s................................................                        [100%]
264 passed, 1 skipped in 280.85s (0:04:40)
exit=0
```

```
# run F3-p0rebase 2026-12-18T11:23:37-06:00 tree ecfb236 + working changes
taskboard: /home/javierg/github/taskboard-wt/p01-integ/taskboard/__init__.py
python: 3.14.10
$ python -m pytest -q -p no:cacheprovider tests/test_followup_notice.py tests/test_status_line.py tests/test_help_keys.py
........................................................................ [ 96%]
...                                                                      [100%]
75 passed in 45.59s
exit=0
```

```
# run F4-guards 2026-12-18T11:23:37-06:00 tree ecfb236 + working changes
taskboard: /home/javierg/github/taskboard-wt/p01-integ/taskboard/__init__.py
python: 3.14.10
$ python -m pytest -q -p no:cacheprovider tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py tests/test_colour_budget_app.py tests/test_hygiene.py tests/test_english.py
........................................................................ [ 86%]
...........                                                              [100%]
83 passed in 124.06s (0:02:04)
exit=0
```

```
# run F5-readersA 2026-12-18T11:23:37-06:00 tree ecfb236 + working changes
taskboard: /home/javierg/github/taskboard-wt/p01-integ/taskboard/__init__.py
python: 3.14.10
$ python -m pytest -q -p no:cacheprovider tests/test_cascade_app.py tests/test_chainmap_app.py tests/test_counters.py tests/test_gantt_link.py tests/test_gantt_milestones.py tests/test_gantt_polish.py tests/test_kanban_readable.py tests/test_link_migration.py tests/test_link_picker.py tests/test_milestone_marks.py tests/test_milestone_offer.py
........................................................................ [ 18%]
........................................................................ [ 36%]
........................................................................ [ 55%]
........................................................................ [ 73%]
........................................s............................... [ 92%]
..............................                                           [100%]
389 passed, 1 skipped in 109.89s (0:01:49)
exit=0
```

```
# run F6-readersB 2026-12-18T11:23:37-06:00 tree ecfb236 + working changes
taskboard: /home/javierg/github/taskboard-wt/p01-integ/taskboard/__init__.py
python: 3.14.10
$ python -m pytest -q -p no:cacheprovider tests/test_milestone_row_at.py tests/test_milestones.py tests/test_project_finish.py tests/test_project_order_app.py tests/test_quick_add.py tests/test_stage_gantt_keys.py tests/test_undo_toast.py tests/test_week_shift_app.py tests/test_when_strip_app.py tests/test_working_days_app.py tests/test_entries_app.py
........................................................................ [ 22%]
........................................................................ [ 44%]
........................................................................ [ 66%]
........................................................................ [ 89%]
...................................                                      [100%]
323 passed in 451.24s (0:07:31)
exit=0
```

```
# run F7-keymapreaders 2026-12-18T11:23:37-06:00 tree ecfb236 + working changes
taskboard: /home/javierg/github/taskboard-wt/p01-integ/taskboard/__init__.py
python: 3.14.10
$ python -m pytest -q -p no:cacheprovider tests/test_present_entries_keys.py tests/test_added_list.py tests/test_lens.py tests/test_marks_manager.py tests/test_boards_home.py tests/test_entries.py tests/test_project_order.py tests/test_legend.py tests/test_when_strip.py tests/test_present_html_at.py tests/test_report_export_app.py tests/test_lens_drawn_app.py tests/test_lens_app.py
........................................................................ [ 19%]
........................................................................ [ 39%]
........................................................................ [ 59%]
........................................................................ [ 78%]
......ss................................................................ [ 98%]
.....                                                                    [100%]
363 passed, 2 skipped in 254.86s (0:04:14)
exit=0
```

Total: 1,638 passed, 4 skipped, 0 failed (1,642 collected: 141 + 265 + 75 + 83 + 390 + 323 + 365).

## 6. trace_check (pasted)

```
$ /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py --req ".dev-flow/2026-12-18-batch-01/incP[01]/01-requirements.md" --base 9cf0f6c --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-01/incP0/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-01/incP1/01-requirements.md
trace_check: 7 US, 162 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 2 gap(s)
exit=1
```

Only the EVID line each increment expects before E5; no US, CASE, TEST or SLICE gap.

## 7. For the next workers (P2/P3 implementers and testers)

1. Every `KEYMAP` row moves 6 pinned tests: `test_quick_add` TC-6175 (74), `test_stage_gantt_keys`
   TC-6412 (`MERGED + 2 + 1`), `test_status_line` TC-6214 (`y` after `S`), `test_present_entries_keys`
   TC-6453 (`INCP0_KEYS`), `test_added_list` TC-4321 (global list ends `S y`), `test_keymap`'s README
   guard; P2's `p`/P3's `Q` re-baseline these again, and `test_help_keys` (width 60: 4 → 5) once.
2. Once the tray holds any row (outcomes too) the main screen's `#counter` shows `y notices` and
   `#statusline` is `ribbon.outcome_room(W − 2, counter cells)` wide: assert exact outcomes with
   `when_strip_fixture.p0_cut(app, text)`; every new `notify(` call changes AT-5801's real census
   (192 today) and must pass `markup=False` or escape (a bad `markup=True` crashes Textual's toast, B8-1).
3. The Plan screen yields `Ribbon` + P0's `StatusRow` (I-P0-3: toast on its clock row, no `y` hint,
   `y` is typed text); `a` opens the add strip, not `TaskModal`; P1's API is `read_plan`,
   `with_size`/`with_solo`, `finished_stages((key, name, Board, Calendar))`, `size_of(step, finished,
   board_key)`, `busy_solo(board, project_id, today)`, `schedule(steps, sizes, busy, cal, today,
   deadline)`, `plan_records(schedule, project_id, phase) -> (list[dict], list[Task])`.
