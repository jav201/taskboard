# E5 fix pass — batch 2026-12-18-batch-01 (the "fixed in this batch" list of `00-e5-rulings.md`)

Worktree `e5-fix` (branch `e5/fix` = `feat/ux-a-batch8-plan` at e307469, the four increments
integrated GREEN). Every test was written first and run RED on this tree (a mutant gap: RED with
the E4 runner's own mutant applied on a scratch copy, GREEN without), then the minimal product
change (only for the five findings), then GREEN. Each run: its own `HOME=$(mktemp -d)`,
`/home/javierg/github/taskboard/.venv/bin/python -m pytest -p no:cacheprovider`,
`PYTHONDONTWRITEBYTECODE=1`. No git command that changes state; `~/.taskboard`, the clipboard and
the other worktrees untouched. Scripts and raw logs: `/tmp/e5fix/` (`one.sh` per-file runner,
`scratch.py` mutant/old-code runner, `probe/perf_cursor.py`, `logs/RED_*`, `logs/GREEN_*`,
`logs/final_*`).

## E5-B8-1 (MAJOR, P0) — the open board recounted only after a change

- **Test:** `tests/test_tray_app.py::test_TC_E5_B8_1_LLR_5806_5_no_recount_without_a_change`
  (a spy on `taskboard.app.live_groups`: 20 cursor keys on the swimlanes, a view switch and a
  typed `E` line → 0 recounts; the `enter` that writes the follow-up → exactly `[1]`; the
  counter then `counter_fixture.196.after_followup_on_e1`; a repaint counter proves the 20 keys
  repainted).
- **RED:** `AssertionError: 20 recounts across 20 cursor keys, none changed the board` — 1 failed.
- **Fix:**
  - `taskboard/models.py:1460` `Board.writes = 0`; `:1594` (`save`) and `:1601`
    (`save_atomic`) bump it first, so a failed write counts too.
  - `taskboard/app.py:1090` `_held_stamp(board, today)`: the board object, `writes`, TODAY and
    each project's `(id, archived, id(entries), len(entries))` — the team sync tick changes
    archive flags and appends projects in memory without a save (`_run_team_sync`), which a
    pure write counter would miss.
  - `taskboard/app.py:3705-3719` `_tray_read(full=False)` returns at once when the stamp equals
    the one last counted (`_tray_counted`, `:3091`); full reads and recounts record it.
- **GREEN:** the new test with TC-6637 ×9 and TC-6638 ×2 — 13 passed.
- **Timing** (`/tmp/e5fix/probe/perf_cursor.py`, the review's `perf3`/`perf4` 20 × 420 board:
  20 projects × 20 open roadblocks + 400 other entries, 400 silent rows, swimlanes, 196×62; one
  `action_cursor(±1)` repaint, best of 5, against the base = the tray read stubbed; two runs each):

  | | cursor repaint | base | delta | recounts in the 5 |
  |---|---|---|---|---|
  | before (E4 tree) | 56.95 / 56.23 ms | 6.12 / 6.10 ms | +50.8 / +50.1 ms | 5 |
  | after | 6.01 / 5.96 ms | 6.03 / 6.21 ms | −0.02 / −0.24 ms | 0 |

  Threshold (within 1 ms of base, best of 5): met. `refresh_view` alone: +50.3 ms → −0.02 ms.

## E5-B8-4 (MINOR → fix-now, P2 + P0) — board paths compared through `boards._key`

- **Tests:**
  - P2 `tests/test_plan_view_app.py::test_tc_e5_b8_4_the_draft_by_the_board_key[relative|case]`
    — `taskboard.__main__.open_app(None, unlisted=<typed path>)` (the `--open` route, the
    registry pointed at the fixture's), the scenario typed, `esc`, switch to Comercial and back,
    `p` → the field holds the text; one draft key `(_key(path), p-globex)`;
    `waiting_drafts() == [Portal Globex]`.
  - P0 `tests/test_tray_app.py::test_TC_E5_B8_4_LLR_5813_2_jump_by_the_board_key[relative|case]`
    — Desarrollo opened with the typed path, the session replayed (targets carry that
    spelling), `B` → Comercial, `↵` on the `11:15` outcome → Desarrollo, Pruebas de carga
    selected, no refusal notice.
  - `[case]` skips on POSIX (a case-changed path is another file there; runs on windows-latest),
    as TC-6671's Windows arm does.
- **RED:** P2 `assert '' == 'Descubrimien...Lanzamiento 2'` (the draft unreachable after the
  switch back); P0 `['Desarrollo is no longer a listed board. Nothing was opened.']`.
- **Fix:** `taskboard/app.py:32` imports `boards._key as board_key`; drafts keyed by it at
  `:7475` (`keep_plan`), `:6017` (the keep's undo), `:7550` (`action_plan`: the key is also
  what `PlanView` receives as `board_path`, so `_hold` and `waiting_drafts` use it unchanged);
  `_tray_jump` `:3830-3835` compares `board_key(...)` for the open board, the active registry
  entries and the unlisted `--open` path.
- **Test helpers re-keyed (Windows parity, assertions unchanged in strength):**
  `plan_view_fixture.draft_of`, `plan_keep_fixture.draft`, TC-6846's `project-name` keys, and
  TC-6908's direct read in `test_plan_quit_app.py` now key through `boards._key` (on Linux the
  key equals the resolved path the fixtures already use; on Windows `normcase` lowercases it).
- **GREEN:** the two new tests with TC-6844/6845/6846, TC-6667..6671 — 9 passed 1 skipped, and
  15 passed 2 skipped.

## E5-B8-3 (MINOR → fix-now, P1/P2) — `with_solo(line, False)` never changes a line's kind

- **Tests:**
  - P1 `tests/test_plan_grammar.py::test_tc_e5_b8_3_with_solo_off_never_changes_the_kind`
    (`line_helpers.solo_kind_kept`: `! by hand 2`, `! by mar 26`, `! - Mockups 3`,
    `!By the river` off → unchanged, still that solo stage; over the 32 pool lines and these 4,
    setting the mark either way keeps the kind `stage`).
  - P2 `tests/test_plan_view_app.py::test_tc_e5_b8_3_alt_s_keeps_the_stage_kind[by|dash]`
    (`alt+s` through the pilot → text and cursor unchanged, no `s`, the reading one solo stage,
    no deadline, no problem).
  - `examples.json` (incP1): the oracle `compute_examples.py` got the same guard and 5 rows
    (`with_solo` 14 → 19, with `|! by mar 26` off → `| by mar 26`) and `solo_kind_kept`. Only
    these were spliced into `examples.json`; a full re-run on this tree also rewrites four
    base-tree facts (`records.shipped_loader_unchanged`, `solo_model.shipped_round_trip_stage`,
    `stage_fields_shipped`, `shipped_drops_solo_keys`) because the tree's loader now keeps
    `solo`, so the re-run output was not kept.
- **RED:** P1 `AssertionError: ('! by hand 2', 'by hand 2')` (with AT-5820 and TC-6768 RED on the
  new rows: 3 failed). P2, on a scratch copy with the old `with_solo`: `'by mar 26' == '! by mar
  26'` and `'- Mockups 3' == '! - Mockups 3'` — 2 failed.
- **Fix:** `taskboard/plan.py:253` — the rewritten line is returned only when `_kind` still reads
  it as a stage, else the line unchanged.
- **GREEN:** `test_plan_grammar.py` 50 passed; the pilot test with TC-6836/6837 13 passed.

## E5-B8-5 (MINOR → fix-now, P0) — the panel at 18 columns or fewer

- **Test:** `tests/test_tray_model.py::test_TC_E5_B8_5_LLR_5810_8_panel_lines_at_any_width` —
  content widths 1–40, the fixture's live groups, the session's notices plus one from the day
  before, the cursor on every row in turn: no exception, every line exactly the width.
- **RED:** `AssertionError: [(8, 'ValueError'), (15, 'ValueError')]` (the review's widths).
- **Fix:** `taskboard/tray.py:345` `room = max(1, …)` before the wrap and the one-line branch;
  `taskboard/tray.py:280` `_line` crops a line wider than the panel (`Text.truncate(w,
  overflow="crop")`). Without the crop, content widths 1–15 still drew lines wider than the
  panel, which `TrayPanel` would wrap onto the next row (`/tmp/e5fix/probe/crop_needed.py`).
- **GREEN:** 1 passed; `test_tray_model.py` whole 27 passed (every exact-width panel case
  unchanged).

## E5-B8-6 (MINOR → fix-now, P0/P1/P2) — dead code, one kind rule

- **Tests:**
  - P0 `tests/test_tray_model.py::test_TC_E5_B8_6_no_unread_name_in_the_tray` and P2
    `tests/test_plan_view_units.py::test_tc_e5_b8_6_no_unread_name_in_the_plan_view` — an AST
    scan (`_m_unread`): no top-level name of the module that nothing loads, imports, reads as
    `<module>.<name>` or names in a test string; no name `app.py` imports from it unread.
  - P1 `tests/test_plan_grammar.py::test_tc_e5_b8_6_read_plan_decides_the_kind_through_kind` —
    `plan._kind` patched to "stage" for any non-blank line → `read_plan` reads three stages, no
    deadline, and both helpers follow.
- **RED:** P0 `{'defined': ['_pad'], 'imported': ['PANEL_W']}`; P2 `{'defined': ['LEGEND_LEFT',
  'LEGEND_FULL', 'LEGEND_SHORT']}`; P1 `['Diseño'] == ['Diseño', '- Mockups', 'by fri']`.
- **Fix:** `taskboard/app.py:68` `PANEL_W` dropped from the `.tray` import; `tray._pad` deleted
  (was `tray.py:272`); `taskboard/plan_view.py:52` the three `LEGEND_*` constants deleted (the
  copy stays once, in `legend_text`; its E4-P23-5 note moved there); `taskboard/plan.py:149`
  `read_plan` dispatches on `kind = _kind(body)` (blank, task, deadline, else stage).
- **GREEN:** 27, 44 and 51 passed in the three files.

## R-E4-B8-26's four mutant test gaps (tests only)

Mutants taken verbatim from `e4_mutants_p2p3.py` (each anchor still matches once on this tree),
applied on a scratch copy by `/tmp/e5fix/scratch.py`; the tests then ran GREEN on the tree
(13 passed).

| LLR | test | RED with the mutant |
|---|---|---|
| 5841.8 | `test_tc_6869_under_80x24` strengthened: a spy on `views.gantt_axis` — every axis the Plan draws is `layout_small.<size>.gantt` cells (20 / 10), ≥ `gantt_min_cells`, `sum − W == clipped_cells` | `[40x12]`: `([0, 0, 0, 0, 0], 10)` |
| 5843.5 | `test_tc_6825_the_wait_names_row_behind_among_two_slots`: Portal Acme gains a solo `Pruebas` Jan 4–8 (the board's first slot); `! QA` still waits behind App móvil · QA (`Row.behind`) → `scenarios.typed.waits` | `'… Portal Acme · Pruebas is solo too …'` |
| 5844.8 | `test_tc_6871_each_board_on_its_own_calendar`: Comercial's file with a US-only calendar → its quad has 2027-02-01 as a working day, the open board's as a holiday | `(date(2027, 2, 1) in …holidays) is False` |
| 5846.4 | `test_tc_6843_a_solo_slot_at_the_calendar_ends[max|min]`: `max` — P1's `busy_solo` stood in to add a slot to `date.max` (P1 itself holds none past 20 years); the Plan paints, status line empty. `min` (layer 0) — the Plan's reading with a slot from `date.min` given to `plan_axis` | `[max]` `'plan preview failed: OverflowError: date value out of range'`; `[min]` `OverflowError` |

Finding on the way (not fixed, outside the list): a slot from `date.min` handed to P1's
`schedule` raises in `plan._blocks` (`start - _ONE`), so the `min` arm stays at `plan_axis`; P1's
`busy_solo` never yields such a slot (R-E3-B8-7). Also seen: at 40×12 the bars rows (26 cells
in a 16-cell widget) wrap onto the next rows instead of being clipped, so a bar sits a row
below its line (pre-existing; LLR-5841.8 says the terminal clips).

## Requirements and case rows added

- incP0: LLR-5806.5 threshold (E5-B8-1), new LLR-5810.8 (E5-B8-5), LLR-5813.2 now by
  `boards._key` (E5-B8-4), the slice row 21 and § 8 note; case rows LLR-5806.5/3, 5810.8/1,
  5813.2/5–6, E5-B8-6/1.
- incP1: LLR-5820.14 amended (kind kept), new LLR-5820.15 (one `_kind`), § 8 note; case rows
  LLR-5820.14/4, 5820.15/1; `examples/compute_examples.py` + `examples.json` rows.
- incP2: *The draft* definition and LLR-5847.3 (keyed by `boards._key`), thresholds on
  LLR-5841.8, 5843.5, 5844.8, 5845.4, 5846.4, 5847.3, § 8 note; case rows LLR-5841.8/3,
  5843.5/4, 5844.8/4, 5845.4/8, 5846.4/3–4, 5847.3/4–5, E5-B8-6/2.

## E4 runner anchors now stale (record for any re-run)

`e4_mutants_p2p3.py`: LLR-5847.2, 5847.3 (`action_plan`'s draft line, E5-B8-4).
`e4_mutants_p0p1.py`: LLR-5820.9, 5820.10, 5821.15 (`read_plan`, E5-B8-6), LLR-5820.14
(`with_solo`, E5-B8-3), LLR-5813.1, 5813.2a–c (`_tray_jump`, E5-B8-4); LLR-5807.1 was already
stale at e307469 (not changed here).

## Final run (each file its own process and HOME, 6 in parallel)

All GREEN, 22 of 22 files (`/tmp/e5fix/logs/final_*.log`, `final_summary.txt`):

| file | result |
|---|---|
| test_tray_app.py | 237 passed, 2 skipped (TC-6671 and TC-E5-B8-4 `[case]`: windows-latest arms) |
| test_tray_keys.py | 18 passed |
| test_tray_model.py | 27 passed |
| test_plan_grammar.py | 51 passed |
| test_plan_ladder.py | 22 passed |
| test_plan_schedule.py | 60 passed |
| test_plan_view_app.py | 202 passed, 2 skipped (TC-6819's windows-latest perf arm; TC-E5-B8-4 `[case]`) |
| test_plan_view_units.py | 44 passed |
| test_plan_keep_app.py | 50 passed |
| test_plan_keep_units.py | 9 passed |
| test_plan_quit_app.py | 17 passed |
| test_stage_solo.py | 11 passed |
| law guards: test_markup_census 6, test_markup_sites 7, test_keymap 24, test_readme 11, test_colour_budget_app 24, test_hygiene 2, test_english 9, test_prism_laws 11, test_help_keys 9 | all passed; no law guard edited |
| test_followup_notice.py (extra: the one other suite that reads the live groups) | 20 passed |

The whole suite was not run (the conductor's rule). Not run on Windows: the two `[case]` arms
and the timing there.
