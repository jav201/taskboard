# E5 fix pass — batch 2026-12-18-batch-02 (batch 9): the «Fixed now» items, test first

Worktree `taskboard-wt/e5fix-b9`, branch `e5/fix-b9` (= `feat/ux-a-batch9-postmortem` at
`3fa1ed4`, the six increments integrated). Binding: `00-e5-rulings.md` (R2/R3 «Fixed now»),
`e5-review-r23.md`, `e5-review-r0r1.md`, `00-e3-rulings.md` R-E4-B9-17.

**Result:** all seven items are fixed test first. Each test was RED on this tree before its fix,
and GREEN after it. R-E4-B9-17 needed no product change: its test is RED with the mutant runner's
exact edit and GREEN on the tree. Every group of the stage's test list is GREEN, run in parallel
processes, each with its own temp HOME (§ Runs). No assertion was weakened, no law guard was
edited, and no git command that changes state was run.

**On `main` too:** E5-B9-9 and E5-B9-10 are pre-existing on `main` 6c7221d. The reviewer's probes
(`/tmp/e5r23probe/p3_flow.py`, `p7_surrogate.py`) were re-run here on the reviewer's
`git archive 6c7221d taskboard` extraction. Its `views.py`, `report_html.py`, `app.py` and
`history.py` have the same sha1 as `git show 6c7221d:taskboard/<f>`. The output:
```
aware+naive -> TypeError can't compare offset-naive and offset-aware datetimes      # E5-B9-9, main
NOT OSError -> escapes _write_report: UnicodeEncodeError                            # E5-B9-10, main
```
The fixes reach `main` with this batch.

## Ownership and file budgets

| item | owner | product files (fix) | test file(s) | requirement text |
|---|---|---|---|---|
| E5-B9-1 | R1 | `history.py` | `test_history_models.py`, `test_history_log.py` | `incR1` LLR-5911.7, LLR-5911.8 (threshold/NC addenda) |
| E5-B9-6 | R3b | `report_html.py` | `test_postmortem_report.py` | `incR3b` LLR-5985.4 (phase-bars clause stated) |
| E5-B9-7 | R3a | `postmortem_view.py` | `test_postmortem_view_app.py` | `incR3a` LLR-5983.6 (new) |
| E5-B9-9 | the FLOW view (canon, no increment) | `views.py` | `test_flow_view.py` | none in an increment — see the item |
| E5-B9-10 | R3a + R3b | `app.py` (R3a); `report_html.py`, `__main__.py` (R3b, R-E3-B9-22) | `test_postmortem_view_app.py`, `test_postmortem_report.py` | `incR3a` LLR-5982.7 (amended); `incR3b` LLR-5985.7, LLR-5985.8 (new) |
| R-E4-B9-17 | R3a | none | `test_postmortem_view_app.py` | `incR3a` LLR-5973.6 (threshold, NC text corrected) |
| E5-B9-11 | R2 + R3a | `postmortem.py` (R2); `postmortem_view.py` (R3a) | `test_postmortem.py`, `test_postmortem_view_units.py` | none (no behaviour change) |

These are the product files per increment in this pass. R1 has 1 (`history.py`), R2 has 1
(`postmortem.py`), R3a has 2 (`postmortem_view.py`, `app.py`) and R3b has 2 (`report_html.py`,
`__main__.py`). Every file is in its owner's list, and no increment is over its 4-file budget.
`app.py`'s change is `_write_report`, which R3a's slice reuses. R3b's `app.py` scope is its two call
sites only (R-E3-B9-22), so the change sits with R3a.

**Fail loud: E5-B9-9's seat.** No increment's slice holds the FLOW view.
- R1 lists `views.render_flow` as «kept unchanged and relied on».
- The fix sits in `views.py`, which is the seat of the E4 fix R-E4-B9-16 F2. The conductor ruled
  that fix at E4 and recorded it with no increment requirement text.
- This pass follows that precedent. The test is in `tests/test_flow_view.py`.
- The requirement text it needs is written below as a **proposed canon row** for the batch-end
  fold, not into an increment's `01-requirements.md`. Placing it under R1 would put `views.py`
  outside R1's slice. The conductor rules where it lands.

## E5-B9-1 (R1): a non-string id never empties the log; explicit records skip unrecordable ids

**Tests (written first):**
- `tests/test_history_models.py::test_tc_e5_b9_1_an_unhashable_id_never_empties_the_log`
  (LLR-5911.7/4). A list id `["x"]` beside `t-api`. `t-api`'s due change writes exactly what the
  same change writes without the odd task, and no failure is noted.
- `tests/test_history_models.py::test_tc_e5_b9_1_no_birth_or_deletion_of_an_unrecordable_id`
  (LLR-5911.7/5). A `constants.id_max` + 1 character task is added and the hostile 65-character
  task is deleted. No line is written, and the every-kind view gives `([], 0)`.
- `tests/test_history_log.py::test_tc_e5_b9_1_the_writer_skips_an_unrecordable_task_and_nulls_its_project`
  (LLR-5911.7/6, LLR-5911.8/2). The writer is handed two `board` records:
  - one whose task is 70,000 characters: 0 written;
  - one whose project is `{"name": "Secret plan for client X"}`: the project is null and the
    text is in no line.

**RED on this tree:**
```
tests/test_history_models.py:710: assert [] == ['{"kind": "d...8T10:30:00"}']          # the list id emptied the snapshot
tests/test_history_models.py:727: assert ['{"task": "b...8T10:30:00"}'] == []          # a birth (and a deletion) of the long ids written
tests/test_history_log.py:1454: AssertionError: assert 1 == 0                          # the 70 KB board line written
3 failed, 96 deselected
```

**Fix** (`taskboard/history.py`):
- `:140` and `:145`: `_recordable(tid) and tid not in tasks` (and the same for `pid`). The id rule
  runs first, so an unhashable id is never hashed.
- `:318-319`: `_finish` drops a record whose `task` is not recordable (LLR-5911.7).
- `:329-330`: `_finish` passes an explicit record's `project` through `_id_or_none`
  (LLR-5911.8).
- `:352-353`: `append_records` returns 0 before it opens the file when every record was
  dropped. No empty file is created and no newline is added.

**GREEN:**
- `3 passed, 96 deselected`.
- The R1 and R2 suites right after the fix: `tests/test_history*.py tests/test_postmortem.py
  tests/test_postmortem_bounds.py` → `334 passed`.
- R2's fixture lines still go through R1's writer unchanged (`write_lines` asserts the bytes).

**Requirement text:** LLR-5911.7 now names the birth, the deletion and a move's `board` record,
and its threshold and NC have E5 addenda. LLR-5911.8 has an E5 addendum. Case rows LLR-5911.7/4–/6
and LLR-5911.8/2 are added (`incR1/02-test-cases-R1.md`, 197 rows).

## E5-B9-6 (R3b): the H section's phase bars find the first phase by position

**Test:** `tests/test_postmortem_report.py::test_tc_7478_phase_bars_find_the_first_phase_by_position`
(LLR-5985.4/6). It checks two things:
- Acme's p90 widths follow R3a's rule (LLR-5980.2) on R2's own compilation: the scale is the
  largest p90 of every row but the first.
- The board's first phase is renamed `Pendiente` in `board.json` and in its history lines. Every
  bar's widths are then equal to the unrenamed board's, the first bar is `Pendiente`, and the
  first phase's note names it.

**RED on this tree:** the renamed board's widths are `[100, 17] …` against `[100, 60] …`. This is
the reviewer's skew: Doing's p90 is 20 % instead of 73 %, and the note is gone.
```
tests/test_postmortem_report.py:729: AssertionError: assert [['100', '17'... ['28', '15']] == [['100', '60'...['100', '53']]
1 failed, 61 deselected
```

**Fix** (`taskboard/report_html.py`, `section_html`):
- `:491-495`: `rest = allp[1:] or allp`. `top` uses the same expression as
  `postmortem_view.phase_rows`, so the view and the section cannot drift.
- `:506-508`: the note is written when `pm.phases.rows[0].phase == phases[0]` (the board's first
  phase), with that phase's escaped plain line in place of the word «Backlog». On a default board
  the bytes are unchanged.

**GREEN:** `1 passed, 61 deselected`. R3b's file is green (§ Runs).

**Requirement text:** LLR-5985.4 states the phase-bars clause: by R3a's rule, by position, never
by a phase's name. Case row LLR-5985.4/6 is added. LLR-5985.4 was `partial`, since its bars clause
had no case.

## E5-B9-7 (R3a): a raising recompile at the date change never ends the app

**Test:** `tests/test_postmortem_view_app.py::test_tc_e5_b9_7_a_raising_recompile_keeps_the_postmortem`
(LLR-5983.6/1). The sequence:
1. Initech is open.
2. `fx.engine(..., raises=ValueError)` patches the engine.
3. The clock moves to Sat Dec 19, and `_tick` runs twice.

The expected result:
- one compile call with the new day;
- exactly one notice `copy_examples.refuse_failed_value`;
- the head unchanged (`numbers to Fri Dec 18`), and the view's day still TODAY;
- the postmortem on top, and the app running.

**RED on this tree:** the exception leaves `_tick`.
```
E   ValueError: broken
tests/postmortem_view_fixture.py:709: ValueError: broken
FAILED tests/test_postmortem_view_app.py::test_tc_e5_b9_7_a_raising_recompile_keeps_the_postmortem
```

**Fix** (`taskboard/postmortem_view.py:1112-1124`): `on_date_change` wraps `_compile` the way
`open_postmortem` does. On an exception it shows `COPY["refuse_failed"]` (warning,
`markup=False`, `NOTICE_TITLE`) and keeps the held compilation and `self.today`. It sets
`self.today` only after a compile that succeeds, then repaints.

**GREEN:** with TC-7466: `2 passed`.

**Requirement text:** LLR-5983.6 (Unwanted) is added, with case row LLR-5983.6/1. R3a now has 86
requirements and 72 LLRs.

## E5-B9-9 (the FLOW view; also on `main`): history lines with and without a UTC offset

**Tests** (`tests/test_flow_view.py`):
- `test_TC_E5_B9_9_flow_reads_lines_with_and_without_a_utc_offset`. A `+00:00` line is mixed
  into three naive lines. `render_flow` paints CYCLE, HEATMAP and THROUGHPUT, and its text equals
  the render over the naive lines alone.
- `test_TC_E5_B9_9_key_7_opens_the_flow_over_an_offset_line`. The app on `7`: the FLOW view
  shows its HEATMAP and the app runs.

**RED on this tree:**
```
views.py:6188: TypeError: can't compare offset-naive and offset-aware datetimes      (both nodes)
2 failed, 129 deselected
```

**Fix** (`taskboard/views.py:6153-6161`): `_flow_parse_at` returns None for a time with
`tzinfo`. This is R1's rule, LLR-5922.4: the log's times carry no zone. The line is dropped the
way a malformed one is.

**GREEN:** `2 passed, 129 deselected`. `test_flow_view.py` is green (§ Runs).

**Requirement text, proposed canon row** (the FLOW view; the batch-end fold places it):
> If a history line's `at` reads as a time with a UTC offset, then the FLOW view shall leave that
> line out of its cycle times, heatmap and throughput, as it does a malformed time, and draw
> without raising (LLR-5922.4's rule; E5-B9-9). Threshold: one task's three naive lines plus one
> `+00:00` line → `render_flow` equal to the render of the three alone; `7` shows HEATMAP with the
> app running; 2/2. NC: parse the offset: `TypeError`: RED. (TC-E5-B9-9)

## E5-B9-10 (R3a + R3b; also on `main`): a lone surrogate never makes the report write fail unhandled

**Tests:**
- `tests/test_postmortem_report.py::test_tc_e5_b9_10_a_lone_surrogate_writes_no_file`
  (LLR-5985.7/1). Acme's clean workspace report is written first. Then workspace and deck are
  written from the board whose Acme task note holds `\ud800`, JSON-escaped on disk. The write
  raises `UnicodeEncodeError`, and the folder holds the same one file with the same bytes.
- `tests/test_postmortem_report.py::test_tc_e5_b9_10_cli_exits_1_and_writes_nothing`
  (LLR-5985.8/1). `taskboard --report "Portal Acme"` exits 1. Stderr starts
  `taskboard: report not written: ` and names the surrogate, and no file is written.
- `tests/test_postmortem_view_app.py::test_tc_7462_a_lone_surrogate_notice_no_offer_no_file`
  (LLR-5982.7/2). The real route is `H` on Acme's postmortem, with the board file holding
  `\ud800` JSON-escaped. The expected result:
  - one notice `Report not (fully) written: <error>` naming the surrogate;
  - no offer, and no file in `reports/`;
  - the app running, with the postmortem on top.

**RED on this tree:**
```
tests/test_postmortem_report.py:1026: assert {'workspace-d...18.html': b''} == {...}     # the same-day file left EMPTY
pathlib/__init__.py:810: UnicodeEncodeError: 'utf-8' codec can't encode character '\ud800' ...  # the CLI: a traceback
2 failed, 62 deselected
E   assert (0 == 1)                                                                     # H: no notice, the app ended
E   UnicodeEncodeError: 'utf-8' codec can't encode character '\ud800' in position 15988: surrogates not allowed
1 failed, 308 deselected
```

**Fix:**
- `taskboard/report_html.py:599-624` (`write_reports`, R3b): every page is rendered and encoded
  (`text.encode("utf-8")`) before the folder or any file is touched. The pages are then written
  with `write_text`, as before, so the Windows newline bytes are unchanged. A page UTF-8 cannot
  encode writes nothing at all.
- `taskboard/app.py:4545` (`_write_report`, R3a): `except (OSError, UnicodeError)`, with the same
  shipped notice and no offer.
- `taskboard/__main__.py:219` (`run_report`, R3b): `except (OSError, UnicodeError)`, giving the
  same exit 1 and the same line.

**GREEN:** `4 passed` (the three nodes and TC-7462/1). The report suites are green (§ Runs).

**Requirement text:**
- R3a: LLR-5982.7 is amended with an `UnicodeError` arm and case row /2.
- R3b: LLR-5985.7 and LLR-5985.8 (Unwanted) are new, with their case rows. R3b now has 29
  requirements and 24 LLRs.

## R-E4-B9-17 (R3a): the 30-column case for LLR-5973.6, with the NC text corrected

**Test:** `tests/test_postmortem_view_app.py::test_tc_7424_30x12_paints` (LLR-5973.6/3). Acme is
opened at 40×12, then the terminal is resized to 30×12. A spy on `cols_for` records the paint.
The expected result:
- body width 29;
- the narrow tier (label, chip and end of `frames.p-acme.40x12.cols`);
- `29 − label − chip − end − gutters < 10`, so only the clamp can give the field;
- `cols.field >= 10`, equal to the axis width;
- every painted row 30 cells, the app running.

**RED with the runner's exact mutant:** the driver `/tmp/e5fix-b9-drv/run_5973_6.py` imports
`evidence/e4_mutants_r3.py` itself. It uses the runner's `MUTANTS` row, its `prepare` (a scratch
copy) and its `run_one`, with the same `-k 'tc_7424 or tc-7424'` selection. It writes no file in
the worktree and no runner json.
```
mutant: the field as the width less the columns, unclamped | edits: [('taskboard/postmortem_view.py',
  'avail = max(10, bw - label - chip - end - gut - right_min)', 'avail = bw - label - chip - end - gut - right_min')]
tc_7424 nodes: [...::test_tc_7424_60x16_paints, ...::test_tc_7424_40x12_paints, ...::test_tc_7424_30x12_paints]
"counts": {"failed": 1, "passed": 2, "deselected": 307}, "result": "KILLED", "detail": "test_tc_7424_30x12_paints"
--- the node's own failure under the same edit (red_5973_6.py):
tests/test_postmortem_view_app.py:1163: in test_tc_7424_30x12_paints
E   assert (4 >= 10)
E    +  where 4 = Cols(label=15, chip=7, field=4, end=0, right=0, gutters=3).field
```

**Fix:** none, because the product is right. **GREEN on this tree:** `-k tc_7424` → `3 passed`.

**Requirement text:**
- LLR-5973.6's threshold gains the 30-column case (3/3).
- The NC now reads «at 30 columns the narrow tier's columns leave 29 − 25 = 4 cells, so the field
  is 4». The old «at 40 columns the axis has 0 cells» is false of the shipped tiers.
- Case row LLR-5973.6/3 is added. The docs of TC-7424/1 and /2 no longer claim a RED at 40 columns.
- The E4 record `e4-mutants-r3.md` is not edited. This file records the kill.

## E5-B9-11 (R2 + R3a): the small simplicity fixes

These are inspection tests: the pass changes no behaviour.
- `tests/test_postmortem.py::test_tc_e5_b9_11_no_unused_parameter_alias_or_dead_test` (R2):
  - `stage_section` reads every parameter it takes (AST name loads);
  - it assigns no alias `count = wd.through` or `upto = end`;
  - `slip_section` has no `fields[...] is not None` test.
- `tests/test_postmortem_view_units.py::test_tc_e5_b9_11_one_cut_helper_and_no_dead_ctx_field`
  (R3a):
  - `postmortem_view._lit is plan_view._lit`;
  - every `Ctx` field is read as `x.<field>`;
  - `body_rows` reads every parameter it takes.

**RED on this tree:**
```
tests/test_postmortem_view_units.py:565: assert <function _lit at …> is <function _lit at …>
tests/test_postmortem.py:1065: assert {'project', 'today'} == set()
2 failed, 122 deselected
each check on this tree: Ctx fields never read as x.<f>: {'today'}
  stage_section aliases: ['count = wd.through', 'upto = end']
  slip_section dead tests: ['fields[kind] is not None']
```

**Fix:**
- `taskboard/postmortem.py` (R2):
  - `:438` `stage_section(stages, own, cal, wd, days, end, since, start)`, without `project` and
    `today`; its caller is `:752`;
  - `:465` `wd.through` inline, and `:473-474` `end` inline;
  - `:603` the always-true test is dropped.
- `taskboard/postmortem_view.py` (R3a):
  - `:36` imports `_lit` from `plan_view`, and the copy is deleted;
  - `:324-334` `Ctx` loses `today`;
  - `:862-868` `body_rows` loses the then-unused `today` parameter, and `:1147-1148` its caller
    is updated.
- The test helper `_x` (`test_postmortem_view_units.py:49`) builds `Ctx` without the day. No
  expected value changes.

**GREEN:** `2 passed`. The R2 suite (`test_postmortem*.py`) and the R3a suites are green
(§ Runs).

## Runs (GREEN, after every fix)

The runner script is `/tmp/e5fix-b9-drv/runall.sh`. It starts one `pytest -p no:cacheprovider`
process per group, all in parallel. Each process has its own `HOME=$(mktemp -d)` and
`PYTHONDONTWRITEBYTECODE=1`, and runs with `/home/javierg/github/taskboard/.venv/bin/python`. The
whole suite was not run (the segmented-tests rule).

| group | files | result |
|---|---|---|
| g1 history (R1) | `tests/test_history_*.py` | `222 passed` |
| g2 engine (R2) | `tests/test_postmortem.py tests/test_postmortem_bounds.py` | `107 passed` |
| g3 view, pilot (R3a) | `tests/test_postmortem_view_app.py` | `310 passed` |
| g4 view units and section (R3a, R3b) | `tests/test_postmortem_view_units.py tests/test_postmortem_report.py tests/test_postmortem_report_page.py` | `108 passed, 21 skipped` |
| g5 FLOW, report, R0a/R0b | `tests/test_flow_view.py tests/test_report_html.py tests/test_palette_seat_*.py tests/test_stage_one_cell.py tests/test_r0_80x24_app.py tests/test_roadblock_workdays.py` | `297 passed, 1 skipped` |
| g6 law guards | `test_markup_census test_markup_sites test_keymap test_readme test_colour_budget_app test_hygiene test_english test_prism_laws test_help_keys` | `103 passed` |
| new nodes only | the 17 nodes of this pass and their neighbours (`-k "e5_b9 or E5_B9 or phase_bars_find or tc_7462 or tc_7424 or tc_7466"`) | `17 passed` |

The skips are the browser nodes, all `could not import 'playwright.sync_api'`:
- in g4, the 21 R3b browser nodes of `test_postmortem_report_page.py`;
- in g5, one `test_report_html.py` node through `tests/report_browser.py:28`.

Both run on the CI.

**An extra group, outside the stage's list (fail loud).** This pass changes `write_reports`,
`_write_report`, `run_report` and `history._finish`. The shipped suites that reach those functions
were therefore run too:
- the files: `tests/test_history.py`, `test_report_cli.py`, `test_report_export_app.py`,
  `test_report_workspace.py`, `test_report_deck.py`, `test_report.py`, `test_lens_app.py`,
  `test_boards_backlog_round.py`, `test_colour_notes.py` and `test_status_line.py`;
- the result: `2 failed, 225 passed, 31 skipped` (the skips are browser nodes).

Neither failure comes from this pass. Both fail the same way on an unmodified copy of HEAD
`3fa1ed4` (`git archive HEAD`, extracted to `/tmp`): `2 failed, 1 passed`.
- **`test_boards_backlog_round.py::test_TC_2409_the_markers`:** a known failure that is
  pre-existing on `main` too (`00-e3-rulings.md`, the R3 integration).
- **`test_status_line.py::test_TC_6214_LLR_5679_1_no_key_changes_and_bindings`:** a new finding
  for the conductor, not fixed here because it is outside this pass's items.
  - It **passes on `main` 6c7221d** (`git archive 6c7221d`: `1 passed`) and fails on the batch
    branch.
  - The frozen seat snapshot was re-baselined for R0a's `^p` row (R-E4-B9-I2), but not for
    R3a's `r Postmortem` row (LLR-5972.1). At index 55 it gets `r Postmortem` where it expects
    `Q New project`.
  - This is a re-baseline of R-E1-R3-6's kind that R3a's list
    (`test_tray_keys`, `test_quick_add`, `test_stage_gantt_keys`) left out.

**Workspace note (fail loud).** Two of my own inspection commands ran without
`PYTHONDONTWRITEBYTECODE`:
- the fixture-JSON look-up and the `frames` columns look-up;
- they wrote gitignored bytecode into `taskboard/__pycache__/` and `tests/__pycache__/` of this
  worktree (created 15:22 and 15:24).

They are left in place: removing them takes an `rm -rf`, which needs the owner's approval.
`git status` shows only the files this pass changed and this record.
