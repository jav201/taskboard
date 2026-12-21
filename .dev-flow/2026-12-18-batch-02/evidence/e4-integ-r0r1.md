# E4 integration — R0a (one palette on `ctrl+p`), R0b (80×24, working days), R1 (the action log)

Worktree `taskboard-wt/b9-integ`, branch `integ/r0-r1` = `feat/ux-a-batch9-postmortem` (bd1360b) +
e4/r1-impl, e4/r1-test, e4/r0b-impl, e4/r0b-test, e4/r0a-impl, e4/r0a-test (80296f3; git merged
them with no conflicts). Every python ran with `HOME=$(mktemp -d)` and the shared venv; no git
command that changes state; the base checks ran on a `git archive` export of bd1360b in `/tmp`.

**Result: GREEN.** 73 test files, 15 parallel processes: 2,924 passed, 7 skipped, 1 failed.
The one failure, `test_present_milestone_row_at.py::test_AT_4656_the_x_deck_is_the_base_deck`, is
pre-existing: it fails on the base export with the same deck sha (`16fc6e72…`), and batch 8's
`full-suite-batch8.txt` lists it as a Linux-only failure that passes on Windows CI. trace_check:
3 gaps, all `EVID` (expected before E5).

## 1. The rulings applied

| ruling | file:line | change |
|---|---|---|
| R-E4-B9-4 | `tests/test_english.py:157-171`, `:180` | TC-206 exempts the `words=` literals of `Key(...)` calls in `keymap.py` only (an AST walk of those keyword values), and asserts there are some, so a stale exemption fails |
| R-E4-B9-5 | `tests/test_keymap.py:29-33` | `RAW_UNIVERSAL` excludes `bar=False` rows. Only the two named tests read it; no assertion changed |
| R-E4-B9-5 | `tests/test_keymap.py:90-94` | `test_the_palette_includes_palette_only_globals` reads `palette_rows`. The R0a tester had already done this; the integrator kept it |
| R-E4-B9-6 | `tests/test_markup_census.py:580-586` | `OptionList` leaves the required sink kinds. The census still scans it (`_widget_sinks`), so an `OptionList` that comes back with content is a sink again |
| R-E4-B9-7 | `README.md:286` | the `ctrl+p` row of LLR-5905.5, word for word, after `B` |
| R-E4-B9-7 | `tests/test_tray_keys.py:317-319` | `len(KEYMAP)` = `keymap_len_after + 2` (76) |
| R-E4-B9-7/8 | `tests/test_added_list.py:885-888` | TC-4321's Global line starts with `^p` |
| R-E4-B9-7 | `tests/test_colour_budget_app.py:569-573` | TC-204 ruled **accepted**: the reason is amended LLR-202.2's own parenthesis (E3-R0-10), and no other TC-204 assertion changed. The ruling is recorded in its comment |
| R-E4-B9-8 | 11 callers | `palette_commands(view)` → `palette_rows(view)`, read as the same `(show, label, action)` tuples or `.action` sets, each with the same membership/count assertion: `test_added_list.py:890`, `test_marks_manager.py:262`, `test_project_order.py:219`, `test_report.py:301,308`, `test_lens.py:480`, `:681`, `test_report_export_app.py:257`, `test_project_order_app.py:1160`, `test_stage_gantt_keys.py:499,511`, `test_tray_keys.py:130`, `:327` |
| R-E4-B9-8 | `tests/test_plan_keep_app.py:42-62`, `:666`, `:880`, `:900` | TC-6861 ×3 and AT-5851. `_help_entries()` puts R0a's two changes (`^p Palette` first, `Q New project`) on P3's entries and asserts they equal `global.gantt.r0a`. `_seat_q()` is P3's `seat.Q` with the label `seat_r0a.q_label.after` |
| R-E4-B9-1 | `incR1/examples/compute_examples.py:430-458`, `:635-638` | `d` `dec 25` runs through the shipped `strip.echo_due` and, on its `cascade` plan, through `plan_move`/`resolve_mode`/`apply_plan`. The undo is `models.restore` of the cascade's snapshot |
| R-E4-B9-1 | `incR1/examples/examples.json` | regenerated: `routes.when_strip` and `routes.due_undo` hold 3 lines each (API pagos due 12-22→12-25; Checkout start 12-23→12-28 and due 12-30→2027-01-04; the undo has the 3 reversed, `undo: true`). Derived values: `bound.sample_lines` 63→67, `avg_line_bytes` 141.5→142.0, `bytes_per_year` 3,537,301→3,550,000, `privacy.lines_searched` 63→67. Nothing else changed |
| R-E4-B9-1 | `tests/test_history_app.py:27-32`, `:85-86` | retired the tester's `flag`-rule deviation for `when_strip`/`due_undo` (`_flag_rule` removed). `d` now runs under the default rule, as `+` and `w` do |
| R-E4-B9-1 | `tests/test_history_models.py:128-129`, `:145-152` | TC-7131 (when) makes every record of `routes.when_strip` at the model layer before its one save. It was a single record |
| R-E4-B9-2 | `taskboard/models.py:1436-1437`, `:1464-1467`, `:1542` | **product defect.** `Board.load` took the baseline twice: once in `cls(...)` and again after the phase spelling. A failing `history.snapshot` was therefore counted 2 per load, while LLR-5917.3 requires `counted` 1 (`test_tc_7133_a_failed_baseline_never_stops_the_load`: `(5 - 3) == 1`). Fix: a keyword-only `_baseline=False` lets `load` take it once, after the spelling. It also saves one snapshot per load |
| R-E4-B9-3 | — | **decided: the code avoids `types`.** The integrated `history.py` imports only `json`, `os`, `re`, `datetime`, `pathlib`, `__future__`, `.models`, `.entries`. `types` was only in the R1 tester's reference shim. LLR-5924.1's allowed set is unchanged, and TC-7161 passes as written |
| R-E4-B9-10 | `incR0b/examples/compute_examples.py:461-463`, `:485-487` | the board's own holiday is written out as `wd.board_holiday.holiday_added` (`2026-12-16`). The regenerated file differs only in that key and `wd.far_past.per_day_walk_s` (a timing, 0.4771→0.4747) |
| R-E4-B9-10 | `tests/test_roadblock_workdays.py:40-47` | `_script_holiday()` now also reads `wd.board_holiday.holiday_added` and asserts it equals the script's source |
| README `Q` | `README.md:314` | `\| \`Q\` / \`P\` \| New project / Projects \| …` (HLR-5851 amended: «the README naming `Q` New project») |

**How the examples were regenerated.** Both scripts are built to run on the base tree. The R1 script
reads the base's `models.py` source for `shipped.*`, compares the shipped `history.read`/`append`, and
so on. The R0b script recompiles shipped functions and asserts each one-line patch applies exactly
once. On the integrated tree the R1 script stops at `shipped.add_task_appends_before_save`
(`ValueError: substring not found`). Each script was therefore run unchanged, apart from the edits
above, at the same relative path in the `git archive` export of bd1360b. The values that change
come from code that is byte-identical on both trees: `strip.py` has no diff, and an AST comparison
finds every top-level function of `models.py` (`plan_move`, `apply_plan`, `snapshot`, `restore`,
`resolve_mode`, `_workdays_between`) equal. The integrated tree's real `d` then reproduces the
regenerated lines: TC-7106 (when) and TC-7127 (cascade undo), with the `flag` deviation retired,
are GREEN. This is a deviation from "run on the integrated tree", and these are its reasons.

## 2. Integration findings (not named by a ruling; each ruled here)

| id | file:line | cause | side | ruling |
|---|---|---|---|---|
| R-E4-B9-I1 | `tests/plan_keep_fixture.py:648-659`, `:662-667`; `tests/test_plan_keep_units.py:103-105` | the README's `Q` row now names `New project` (HLR-5851 amended), and P3's `readme.rows` (LLR-5851.3) quoted the old Name cell `Projects`. TC-6862 (keys-table, no-p) and AT-5851 failed on it | requirement (LLR-5851.3's row text predates HLR-5851's amendment) | `fx.readme_rows()` puts the seat label `seat_r0a.q_label.after` in front of `Projects` in that one row and checks every other row as committed. **Canon fold:** LLR-5851.3's row text reads `New project / Projects` |
| R-E4-B9-I2 | `tests/test_status_line.py:1405-1417`; `tests/test_present_entries_keys.py:53-56`, `:116`, `:120-121`, `:124-127` | frozen seat snapshots (TC-6214 post-incS1 bindings; TC-6453 base app pairs) meet the new `ctrl+p` row (LLR-5905.1). TC-6214 also meets `Q`'s new label | test (unlisted re-baselines of R-E4-B9-8's kind) | the ^p row is inserted after `B` (priority, from `seat_r0a.ctrl_p_row`) and Q's label taken from `seat_r0a.q_label`. TC-6453 sets `ctrl+p` apart the way it sets apart incP0's `y` (E3-P0-6) and asserts the pair is exactly `("ctrl+p", "command_palette")` |
| R-E4-B9-I3 | `tests/test_lens.py:395-406` (TC-6017); `tests/test_tray_app.py:1842-1849`, `:1864` (AT-5806) | the three fixture boards share one folder. The open board's write now appends its records to the `history.jsonl` beside it (R1: LLR-5911.1, LLR-5914.1, LLR-5918.1), so "the other boards' folder is unchanged" saw a new file | test (the fixtures predate R1) | that folder may gain exactly the open board's `history.jsonl`. TC-6017 also asserts its records name DEV's task only. AT-5806 keys the file with `snapshot`'s own `str(relative_to)` form, so it runs on Windows too |
| R-E4-B9-I4 | `tests/test_tray_model.py:197-200` (TC-6601); `tests/test_tray_app.py:419-423` (AT-5801) | R0a adds 3 `notify(..., title=PALETTE_TITLE, markup=False)` refusal sites in `app.py` (LLR-5903.2/.3). The incP0 notify census counted them as shipped | test | they are new sites and are set apart as E4-P23-8 did for `Plan` (TC-6601). AT-5801's real count gains +3 (161; total 198) |
| pre-existing | `tests/test_present_milestone_row_at.py:291` (AT-4656) | the deck sha differs on Linux | environment (not this batch) | none: it fails on the base export with the same sha, and batch 8 lists it as passing on Windows CI |

## 3. Pending (outside this hand-back)

- R-E4-B9-9's note in `incR0/e1-notes.md`'s audit table was not written (not in this E4 order).
- Canon fold: LLR-5911.2's threshold "`routes.when_strip` (1 line)" reads 3 lines (R-E4-B9-1), and
  LLR-5851.3's README row reads `New project / Projects` (R-E4-B9-I1).
- A-R0a-4 (Spanish words not listed) stays with the owner, as ruled.

## 4. Runs

Every process printed `/home/javierg/github/taskboard-wt/b9-integ/taskboard/__init__.py` as
`taskboard.__file__` and ran `HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m
pytest -p no:cacheprovider -q -rfE --tb=short <files>` from the worktree root. The full transcripts
(commands, `__file__`, failures, summaries, the base run of AT-4656, the regenerations and
trace_check) are in `e4-integ-r0r1-runs.txt` beside this file.

| group | files | result |
|---|---|---|
| g00 | test_tray_app.py | 237 passed, 2 skipped in 309.50s (0:05:09) |
| g01 | test_capture_view.py | 155 passed in 182.89s (0:03:02) |
| g02 | test_plan_view_app.py, test_present_polish.py, test_english.py, test_stage_one_cell.py | 241 passed, 2 skipped in 303.18s (0:05:03) |
| g03 | test_lens_app.py, test_kanban_readable.py, test_present_entries_deck.py, test_lens.py, test_tray_model.py | 285 passed in 171.32s (0:02:51) |
| g04 | test_history_app.py, test_project_finish.py, test_hotfix_2026_11_05.py, test_history_log.py, test_plan_keep_units.py | 212 passed, 1 skipped in 101.95s (0:01:41) |
| g05 | test_quick_add.py, test_gantt_polish.py, test_task_created.py, test_colour_budget_app.py, test_plan_view_units.py, test_markup_census.py | 178 passed in 198.13s (0:03:18) |
| g06 | test_history_app_project.py, test_gantt_board.py, test_boards_move.py, test_present_html_at.py, test_help_keys.py, test_prism_laws.py | 153 passed in 140.64s (0:02:20) |
| g07 | test_entries_app.py, test_lens_drawn_app.py, test_modal_keys.py, test_present_backlog_round.py, test_history.py, test_readme.py | 133 passed in 159.99s (0:02:39) |
| g08 | test_status_line.py, test_marks_manager.py, test_legend.py, test_present_milestone_row_at.py, test_history_models.py, test_help_clip.py | 1 failed, 138 passed in 84.71s (0:01:24) |
| g09 | test_present_html_export.py, test_setup_help.py, test_followup_notice.py, test_report_export_app.py, test_entries.py, test_history_moves.py | 284 passed, 2 skipped in 52.86s |
| g10 | test_palette_seat_app.py, test_colour_palette.py, test_boards_home.py, test_cleanup.py, test_report.py, test_hygiene.py | 240 passed in 385.58s (0:06:25) |
| g11 | test_project_order_app.py, test_stage_gantt_lower.py, test_palette_seat_units.py, test_present_entries_keys.py, test_keymap.py | 114 passed in 126.02s (0:02:06) |
| g12 | test_added_list.py, test_stage_gantt_keys.py, test_r0_80x24_app.py, test_roadblock_workdays.py, test_present_entries_views.py | 184 passed in 198.45s (0:03:18) |
| g13 | test_stage_gantt_frame.py, test_plan_keep_app.py, test_tray_keys.py, test_markup_sites.py, test_flow_view.py, test_project_order.py | 240 passed in 325.84s (0:05:25) |
| g14 | test_boards.py, test_boards_concurrency.py, test_rescue.py, test_archive.py, test_momentum.py | 130 passed in 13.51s |

Scope: the three increments' 10 new test files; every re-baselined file (23 from the E4 branches,
9 more from this integration); the 9 law guards; every file that imports `history` (4 more),
reads `palette_commands`/`palette_rows` (1 more), presses `ctrl+p`/`?` (13 more) or reads
roadblock days (3 more); and, for the `Board.load` fix, `test_boards`, `test_boards_concurrency`,
`test_rescue`, `test_archive` and `test_momentum`. That is 73 files, not the whole suite.

**Total: 2,924 passed, 7 skipped, 1 failed (AT-4656, pre-existing: see §2).**

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /home/javierg/.claude/skills/dev-flow/trace_check.py \
    --req .dev-flow/2026-12-18-batch-02/incR0a/01-requirements.md .dev-flow/2026-12-18-batch-02/incR0b/01-requirements.md \
          .dev-flow/2026-12-18-batch-02/incR1/01-requirements.md --base 6c7221d --src taskboard
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-02/incR0a/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-02/incR0b/01-requirements.md
EVID   no 04-validation.md beside .dev-flow/2026-12-18-batch-02/incR1/01-requirements.md
trace_check: 4 US, 160 active requirements (0 withdrawn), checks run: US, CASE, TEST, SLICE, EVID, 3 gap(s)
exit=1   (EVID only, expected before E5: 0 findings)
```

## 5. For the next workers (R2/R3)

- **R1 reader:** `history.read(board_path, every_kind=True) -> (records, skipped)` never raises,
  reads at most 64 MiB, and is never memoised. It returns every kind in the shapes of
  `incR1/01-requirements.md` §1: legacy lines become `phase` records with `project: None`, and
  phase lines carry no `project` (R-E3-B9-10). Reassignments come from `project` kind `from`/`to`.
  The default view (`every_kind=False`) is the shipped phase-only one, memoised by size and mtime.
  `Board.load` takes its baseline once (R-E4-B9-2). Write new routes through
  `Board.log_next(records, undo)` followed by one `save`/`save_atomic`, never through `history.append`.
- **R0a palette API:** a new command is one `Key(...)` row in `keymap.KEYMAP` (with
  `words=(…)` for its Spanish search words; R3 adds `postmortem`). `palette_rows(view, home)`,
  `palette_tier`/`title_tier`, `works_in`/`help_line` and `refuse_view`/`refuse_screen` derive
  everything, and `app.SeatCommands` (`PALETTE_TITLE = "Palette"`) lists it with no further code.
  `palette_commands` no longer exists.
- Adding a seat row breaks the frozen seat snapshots (TC-6214, TC-6453, `test_tray_keys`
  76, TC-4321's Global line, `test_plan_keep_*` pinned line). A new `notify` title breaks the
  incP0 census (TC-6601/AT-5801). Plan those re-baselines in the case table.
