# Batch-end corrective pass — batch 2026-12-18-batch-02 (batch 9)

Worktree `taskboard-wt/be9`, branch `be/corrective9` (= `feat/ux-a-batch9-postmortem` at
`2bb4f6e`). Input: the full battery's 18 failures (`full-suite-batch9-first.txt`; transcripts
`~/.claude/jobs/c61cbb58/tmp/full9/out-grp.0*.txt`). 3 of them fail on `main` on Linux too and are
not this batch's: TC-2409, AT-4656 and `test_precommit_gate`. This pass covers the other 15.

**Result: 14 of 15 GREEN, 1 BLOCKED (R-BE-B9-4).**
- **No product file changed.** None of the 15 failures is a product defect.
- **13 `history.jsonl` failures (R-BE-B9-1, R-BE-B9-4).** They are not a product defect. The file
  is written by the tests' own fixture saves *before* the run under test. R1 does what its
  requirement says, and so does the older canon: a failed or refused run leaves the history file
  byte-identical.
- **R-BE-B9-4 is blocked.** The setup edit it needs was refused by the session's auto-mode check
  as an edit to a shipped test. It waits for the owner.
- **Nothing was weakened.** No assertion was weakened and no law guard was edited. No git
  command that changes state was run.

## R-BE-B9-1 — `history.jsonl` beside the board: the fixture logs its own setup (12 nodes)

- **Tests:**
  - `test_milestone_offer.py`: TC-615 any failure ×3 (`backup`, `log`, `save`), TC-616 `↵` with
    nothing checked, AT-605, AT-606.
  - `test_link_migration.py`: TC-515 marked or unreadable, TC-515 any failure ×3, TC-515
    read-only, AT-508.
- **Cause (side: test, fixture).** None of the four suspected product causes holds:
  - a failed save does not append (`Board._log_write(False)` returns first, `models.py:1647`);
  - the mark or migration write is not counted (settings are untracked);
  - an empty write does not create the file (`append_records` returns before `open`);
  - load does not write.

  The real cause is in `tests/kg_board.py:176-190` (`shifted`). It calls `build()`, which
  constructs the `Board`, so R1 takes the baseline at the board's 2026-09-30 dates. It then
  shifts every date to today in memory and calls `save()`. R1 logs that save's differences, so
  every shifted date becomes a `date` record in `history.jsonl`. `legacy()` and
  `test_milestone_offer._legacy` (`one_day` and then `save`) inherit the file or add to it. The
  tests' `_beside(path) == set()` was written before R1 and sees a file the run under test never
  touched.
- **Measured** (scratch script, temp HOME):
  - `kg_board.legacy` leaves 57 lines in `history.jsonl`; `_legacy` leaves 60.
  - The read-only link migration runs and returns `board.json: Permission denied`. The history
    file's sha1 is `43dd76d4ae` before and after, 57 lines both times.
- **Requirement:**
  - R1's definition of the baseline: «a board object's tracked state when it was built or loaded»
    (`incR1/01-requirements.md:153`).
  - LLR-5917.2 (a write that raises writes no record) and LLR-5917.5 (a write with no record
    neither creates nor opens the file). Both hold.
  - The canon rows these tests guard hold too: LLR-505.2 / D-530 for the link migration, and
    LLR-605.2 / US-605 for the milestone offer («a failure leaves the file untouched», «no file
    of this run beside it»).
- **Fix (test fixture only, no assertion touched):**
  - `tests/kg_board.py:194` adds `fresh(b)`, which rebuilds the board object in its present
    state so the baseline is that state. Its docstring names R1's rule and R-BE-B9-1.
  - `tests/kg_board.py:189`: `shifted` saves `fresh(b)`, so the shifted board is born shifted,
    as a board the shipped app left on disk. `legacy()` then has no tracked change and writes no
    history.
  - `tests/test_milestone_offer.py:52`: `_legacy` saves
    `kg_board.fresh(kg_board.one_day(...))`, so the one-day dates are setup, not changes. A
    comment names R-BE-B9-1.
- **RED** on the unmodified tree: the 12 nodes fail with `{'history.jsonl'} == set()`
  (`/tmp/be9fix/keep/red-test_*.txt`, as in the full battery).
- **GREEN:** `test_milestone_offer.py` 36 passed (all but R-BE-B9-4); `test_link_migration.py`
  27 passed, 1 skipped. The skip is Windows-only, at `:534`.
- **The shared fixture's consumers were re-run** because `shifted` changed. All are GREEN
  (§ Runs): `test_cascade_app`, `test_chainmap(_app)`, `test_cleanup`, `test_colour_budget(_app)`,
  `test_details_links`, `test_english`, `test_gantt_board`, `test_gantt_link`,
  `test_gantt_milestones`, `test_gantt_polish`, `test_kanban_milestones`, `test_kanban_readable`,
  `test_link_picker`, `test_links`, `test_milestone_offer_seam`, `test_milestones`,
  `test_startup_backdrop`, and `test_status_line` (through `status_line_fixture.py`).

## R-BE-B9-2 — TC-6214, the frozen seat snapshot misses R3a's `r Postmortem` (R-E5-B9-2)

- **Cause (side: test, re-baseline).** R3a adds one seat row, `r` / `postmortem` / `Postmortem`,
  palette-only and not a priority binding (LLR-5972.1). It sits right after `p` Plan, and `Q`
  follows it. The snapshot was frozen before R3a. This is a known item: R-E5-B9-2, and
  `05-batch-end.md` § Corrective passes.
- **Requirement:**
  - LLR-5972.1 (incR3a);
  - R-E1-B9-8 / R-E1-R3-6, the accepted re-baselines;
  - LLR-5679.1 stays scoped to incS3's tree (E3-P0-6).
- **Fix:**
  - `tests/test_status_line.py:98` loads incR3a's `examples.json` beside incR0a's.
  - `tests/test_status_line.py:1418-1427` inserts `seat.row` right after the row whose action is
    `seat.after` (`plan`). The row is read from the examples, never retyped.
  - The length check is re-baselined from `+ 3` to `+ 4` (`y`, `Q`, `^p`, `r`). This line was
    never reached in the RED run.
  - The comment names R-E5-B9-2, R-BE-B9-2 and R-E1-B9-8 / R-E1-R3-6.
- **RED:** `At index 55 diff: {'keys': 'r', 'action': 'postmortem', …} != {'keys': 'Q', …}`.
  **GREEN:** `test_status_line.py` 46 passed.

## R-BE-B9-3 — TC-6601, the notify call-site census counts R3a's two `Postmortem` refusals as shipped

- **Cause (side: test, re-baseline).** `app.py` counts 155, and the census expects 154 − 1 = 153.
  The 2 extra calls are R3a's new `self.notify(text, title=PM_TITLE, severity="warning",
  markup=False)` sites. They are the `refuse` helpers of `action_postmortem` (`app.py:7681`) and
  `open_postmortem` (`app.py:7699`).
  - R3a's third site, `palette_run` over the postmortem, is `Palette`-titled. R-E4-B9-I4's
    exclusion already sets it apart.
  - R0a's palette refusals are excluded too. R1's history notice adds no `notify` call in
    `app.py`.
  - The R3 integration re-baselined AT-5801 (`test_tray_app.py`, row 5 of `e4-integ-r3.md`:
    161 → 164). TC-6601 was not in that segmented run.
- **Requirement:**
  - LLR-5801.1 / .4: the shipped sites are unchanged.
  - R3a's sites: LLR-5970.2–.4, LLR-5970.7, LLR-5971.2.
  - The precedent: R-E4-B9-I4 (`Palette`) and E4-P23-8 (`Plan`).
- **Fix:**
  - `tests/test_tray_model.py:199-203`: a call titled by the name `PM_TITLE` is set apart as a
    new site, as the precedent does, and counted.
  - `tests/test_tray_model.py:209-211` adds the pin `assert postmortem == 2`, so the census is
    not loosened. A third `Postmortem` site, or a missing one, turns it RED.
  - The shipped expectation, `census - 1` (153), is unchanged.
- **RED:** `{'app.py': 155, 'modals.py': 37}`, `155 == (154 - 1)`. **GREEN:** `test_tray_model.py`
  27 passed.

## R-BE-B9-4 — TC-615 «none chosen» — BLOCKED, needs the owner's approval

- **Test:** `test_milestone_offer.py::test_TC_615_none_chosen_marks_without_backup_and_counts_the_ineligible`.
- **Cause (side: test, setup).** Once R-BE-B9-1 is fixed, the one line left in `history.jsonl`
  is `{"task": "to3", "from": "Review", "to": "Done", …}`.
  - The test moves `to3` to Done in memory, with no save, to make it ineligible. The offer's own
    marking `save_atomic` then carries that move, and R1 logs it, as it must: «the baseline … when
    it was built or loaded» and every successful write logs its differences.
  - In the app this cannot happen. The offer runs right after the load, so no unsaved move rides
    on its save.
  - A product change that kept this save off the log would contradict R1. It was not made.
- **Proposed fix (not applied):** at `tests/test_milestone_offer.py:166-167`, after
  `b.task_by_id("to3").phase = "Done"`, add `b = kg_board.fresh(b)` with a comment: «done as the
  board is loaded (R-BE-B9-4): the offer runs right after the load, so no unsaved move rides on
  its save». The assertion stays unchanged.
- **Why it is not applied:** the session's auto-mode check refused this Edit as a change to a
  shipped test's setup. Under the rules it was not routed around.
- **State:** RED (`{'history.jsonl'} == set()`, `test_milestone_offer.py:169`). Every other node
  in the file is GREEN.

## R-E2X-B9-8 — the graph record fixes (record only)

These are graph text only. No node, entity or edge was added or removed, and no product, test or
requirement file was touched.

| item | graph | change |
|---|---|---|
| 1 | `incR1/graph-R1.cw.md`, `Board.__init__` / `Board.load` | `in:` gains `bool _baseline = True`; the baseline goes through `_take_baseline()`, or is empty with `_baseline=False`; `load` builds with `_baseline=False`, snaps the spelling, then takes the baseline once (R-E4-B9-2, LLR-5917.3). This clears finding #74 |
| 2 | `incR1/graph-R1.cw.md`, `append_records` | `req:` + LLR-5911.7, .8: an unrecordable task is dropped, the project is written null, and it returns 0 before the file opens when nothing is left (E5-B9-1) |
| 3 | `incR3a/graph-R3a.cw.md`, `PostmortemView.on_date_change` | `req:` + LLR-5983.6: the guarded recompile (E5-B9-7) |
| 4 | `incR2/graph-R2.cw.md` | `stage_section` without `Project project`; the inputs use the code's names (`stages_`, `rb`, `unf`, `sl`, `ph`, `es`, `kind`, `m`, `pid`, `xs`); a header note names R-E2X-B9-8. An ast check finds all 10 `in:` lists equal to the code's parameters |
| 5 | `incR3a/graph-R3a.cw.md`, `ProjectPicker.compose` | one `Label` of two rows (E-h) |
| 6 | `incR3a/graph-baseline-R3a.cw.md` `_write_report`, `incR3b/graph-baseline-R3b.cw.md` `write_reports`, `incR1/graph-R1.cw.md` header | the `UnicodeError` arm (E-d); `render_flow`'s helpers `_flow_heatmap` and `_flow_parse_at` named (E-e) |
| 7 (part) | `incR0a/graph-baseline-R0a.cw.md:78`, `:153`; `incR0a/graph-R0a.cw.md:17` | `TaskboardApp.open_on_board` → `open_on_board`, and its `in:` set to the code's `(app, bid, task_id)` |

**Not applied:**
- **Item 7, `esc` → `_e`:** `graph-R3b.cw.md` also uses `esc`, so renaming only the baseline would
  split the pair.
- **Item 7, `render_deck` → `render`:** that name is already a node in the same graph
  (`report_workspace.py`), so it would be ambiguous.
- **Item 8:** it names no node.

**Lint** (`code-wire/tools/codewire_lint.py`, temp HOME): `not read=0` on all seven edited graphs.

| graph | nodes | entities | edges |
|---|---|---|---|
| R0a baseline | 14 | 4 | 10 |
| R0a | 16 | 4 | 18 |
| R1 | 26 | 8 | 43 |
| R2 | 31 | 13 | 68 |
| R3a | 57 | 10 | 82 |
| R3a baseline | 37 | 6 | 18 |
| R3b baseline | 10 | 4 | 6 |

The signature check was not re-run, because it needs a throwaway clone with marks.

## LLR-5921.3 — the case rows for the FLOW view clauses (`00-e3-rulings.md`)

`incR1/02-test-cases-R1.md:225-226` adds two rows:
- **LLR-5921.3/4:** the UTC-offset clause (E5-B9-9, R-E5-B9-1), covered by
  `test_flow_view::test_TC_E5_B9_9_*` (2 tests).
- **LLR-5921.3/5:** the edge-day clause (R-E4-B9-16 F2), covered by
  `test_flow_view::test_R_E4_B9_16_F2_*` (3 tests).

All five named tests exist, and `test_flow_view.py` has 131 passed. The trace check was re-run
in its six-file form (`batch-end-trace-check.txt`): `8 US, 355 active requirements (2 withdrawn)
… 0 gap(s)`.

## Runs

Each test file ran in its own process with its own `HOME=$(mktemp -d)`, 8 at a time
(`/tmp/be9fix/run1.sh`, `/home/javierg/github/taskboard/.venv/bin/python -m pytest -q`). The whole
suite was never run. 36 files; 35 exit 0, 1 exit 1 (R-BE-B9-4).

| group | files and results |
|---|---|
| the failing files | `test_milestone_offer` 1 failed (R-BE-B9-4) / 36 passed; `test_link_migration` 27 passed, 1 skipped (Windows only); `test_status_line` 46; `test_tray_model` 27 |
| R1 | `test_history_app_project` 43, `test_history_app` 72, `test_history_log` 68, `test_history_models` 31, `test_history_moves` 8 |
| law guards | `test_markup_census` 6, `test_markup_sites` 7, `test_keymap` 24, `test_readme` 11, `test_colour_budget_app` 24, `test_hygiene` 2, `test_english` 9, `test_prism_laws` 11, `test_help_keys` 9 |
| `kg_board.shifted` consumers | `test_cascade_app` 15, `test_chainmap_app` 8, `test_chainmap` 11, `test_cleanup` 12, `test_colour_budget` 14, `test_details_links` 5, `test_gantt_board` 54, `test_gantt_link` 16, `test_gantt_milestones` 29, `test_gantt_polish` 34, `test_kanban_milestones` 71, `test_kanban_readable` 178, `test_link_picker` 9, `test_links` 32, `test_milestone_offer_seam` 2, `test_milestones` 42, `test_startup_backdrop` 9 |
| FLOW view | `test_flow_view` 131 |

The RED and GREEN transcripts are in `/tmp/be9fix/keep/` (`red-*.txt`, `green/*.txt`).

## Files changed

- **Tests:** `tests/kg_board.py`, `tests/test_milestone_offer.py`, `tests/test_status_line.py`,
  `tests/test_tray_model.py`.
- **Records:** `incR1/02-test-cases-R1.md`, and the seven graphs above.
- **Product:** none.

## R-BE-B9-4 (applied with the owner's OK, 2026-12-19)

The setup line `b = kg_board.fresh(b)` follows line 166 of `tests/test_milestone_offer.py` (TC-615 none_chosen). The assertion is unchanged, and the test is GREEN.
