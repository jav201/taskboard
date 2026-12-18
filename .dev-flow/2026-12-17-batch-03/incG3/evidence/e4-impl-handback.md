# E4 implementer hand-back — incG3 (batch 2026-12-17-batch-03)

Worktree `/home/javierg/github/taskboard-wt/g3-impl` (base `597412a`). Files changed: `taskboard/views.py`,
`taskboard/app.py`, `taskboard/keymap.py` only. No test written; no git state changed.

## Summary

- **views.py** — the stage gantt beside the shipped gantt: `StageScope`/`StageScoped`, `_stage_scope`
  (the stage-mode predicate), `stage_gantt` (frame + row map), `_stage_axis`, `_stage_gantt_rows` (folds
  0–4, `no stage` group), `_stage_state`/`_stage_chip`/`_stage_cells` (colour rule, overrun), the LOG band
  (`_log_rows`/`_log_cells`/`_log_block_marks`/`_log_point_marks`), OPEN ROADBLOCKS (`_roadblock_rows`/
  `_roadblock_row`), `_ahead_line`, `_thread_lines` (8-follow-up cap), `_is_finished`/`_goal_of`/
  `_retro_facts`/`_retro_rows` (20-row and 60-line caps), `_stage_legend`, `_frame_rule`, `_literal_cell`.
  `render_view` gains `stage_sel`/`stage_rows` and dispatches on `_stage_scope` (unfiltered board);
  `render_gantt`/`_gantt_frame` untouched.
- **app.py** — `stage_sel`/`_stage_rows` state; `_stage_scope`, `_mirror_stage_sel`, `_stage_sel_reset`;
  stage branches in `_select_first`, `action_cursor`, `action_focus_cycle`, `action_focus_exit`;
  `refresh_view` keeps ONE `#board` update fed by `render_view` (heal + at most two repaints, then scroll
  the selected row into view through the row map); `enter_lens`/`leave_lens` reset `stage_sel`;
  new `action_stage_move` (refusals, `Task.stage` write, undo entry, `save_atomic` with R-E5-1 rollback,
  lens recompose, `_outcome`).
- **keymap.py** — exactly two rows: `<` `stage_move(-1)` Stage−, `>` `stage_move(1)` Stage+, gantt-scoped.

Examples: **344 checks held, 0 failed** in the harness; three checks were adapted where an example and a
requirement disagree, and are therefore reported as **did not hold as written**:
- `roadblocks.<project|board|lens_acme|all>.80x24.rule` (4): the example rule is 95 cells at 80 columns;
  checked instead as the same title part plus an exact 80-cell line (LLR-5728.3) — D7.
- `threads.<scope>.<194x29|118x30|80x24>.sel_none`: examples.json holds the prototype's thread text with no
  height gate; checked instead as THREAD absent below 45 rows (LLR-5726.4's own threshold).
- `ownerless counted` at 80×24: the shipped `header` drops the right summary when it does not fit at 80
  columns, so `2 open roadblocks` is checked in the list there (196/118 hold in the head).
**Could not run as written: 1** — LLR-5729.4's "at: "nope" still counted" (F1).

## Examples run

The harness (throwaway, outside the repo, copied to `evidence/e4-impl-harness/`) builds the prototype's
three-board fixture (`prototypes/stages/common.py` data read with `ast`, nothing executed but the literal
definitions) in the product's storage — `Project.stages` with stored `state`/`closed`, `Task.stage`,
I-G2-1 entries (follow-ups/resolutions as `parent` entries), people with `email` — under a throwaway
HOME, today frozen to 2026-12-17, clipboard stubbed. Every expected value is read from
`incG3/examples/examples.json`.

### 1. Layer 0 — views against examples.json (`check_views.py`): 229 held / 0 did not hold

Covers `headers.*` (title, right, lens chip), `axes.project.*`, `axes.all.*`, `ruler_project_196`,
`rows.<5 scopes>.<4 sizes>` (so every chosen fold), `stage_rows.<5 scopes>.<4 sizes>`, `logs.*.*`,
every frame line exactly the width, `legend.*`, `folds.*.*.total_rows/scrolls`, `roadblocks.*.*.rows`,
`ahead.*.*`, THREAD at 196×62 (`sel_none`, `sel_e6`) and absent below 45 rows, `retro.rule/facts/blocks/
blocks_196/log_back`, the finished line, `rows_by_fold_sel_s3_80`, `search.project/board/no_match`,
`literal.*`, and the byte-identical shipped gantt without stages (196×62, 118×30, with a `/` query).

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /tmp/g3impl/check_views.py   # copy in evidence/e4-impl-harness/check_views.py
HELD   headers.project.title/right
HELD   headers.board.title/right
HELD   headers.lens_acme.title/right
HELD   headers.lens_acme.lens chip
HELD   headers.all.title/right
HELD   headers.all.lens chip
HELD   headers.retro.title/right
HELD   axes.project.196
HELD   axes.project.194
HELD   axes.project.118
HELD   axes.project.80
HELD   axes.all.196
HELD   axes.all.194
HELD   axes.all.118
HELD   axes.all.80
HELD   ruler_project_196
HELD   rows.project.196x62
HELD   stage_rows.project.196x62
HELD   logs.project.196x62
HELD   width.project.196x62
HELD   legend.project.196x62
HELD   folds.project.196x62.total
HELD   roadblocks.project.196x62.rows
HELD   roadblocks.project.196x62.rule
HELD   ahead.project.196x62
HELD   threads.project.196x62.sel_none
HELD   rows.project.194x29
HELD   stage_rows.project.194x29
HELD   logs.project.194x29
HELD   width.project.194x29
HELD   legend.project.194x29
HELD   folds.project.194x29.total
HELD   roadblocks.project.194x29.rows
HELD   roadblocks.project.194x29.rule
HELD   ahead.project.194x29
HELD   threads.project.194x29.absent
HELD   rows.project.118x30
HELD   stage_rows.project.118x30
HELD   logs.project.118x30
HELD   width.project.118x30
HELD   legend.project.118x30
HELD   folds.project.118x30.total
HELD   roadblocks.project.118x30.rows
HELD   roadblocks.project.118x30.rule
HELD   ahead.project.118x30
HELD   threads.project.118x30.absent
HELD   rows.project.80x24
HELD   stage_rows.project.80x24
HELD   logs.project.80x24
HELD   width.project.80x24
HELD   legend.project.80x24
HELD   folds.project.80x24.total
HELD   roadblocks.project.80x24.rows
HELD   roadblocks.project.80x24.rule (80: right part dropped, width 80)
HELD   ahead.project.80x24
HELD   threads.project.80x24.absent
HELD   rows.board.196x62
HELD   stage_rows.board.196x62
HELD   logs.board.196x62
HELD   width.board.196x62
HELD   legend.board.196x62
HELD   folds.board.196x62.total
HELD   roadblocks.board.196x62.rows
HELD   roadblocks.board.196x62.rule
HELD   ahead.board.196x62
HELD   threads.board.196x62.sel_none
HELD   rows.board.194x29
HELD   stage_rows.board.194x29
HELD   logs.board.194x29
HELD   width.board.194x29
HELD   legend.board.194x29
HELD   folds.board.194x29.total
HELD   roadblocks.board.194x29.rows
HELD   roadblocks.board.194x29.rule
HELD   ahead.board.194x29
HELD   threads.board.194x29.absent
HELD   rows.board.118x30
HELD   stage_rows.board.118x30
HELD   logs.board.118x30
HELD   width.board.118x30
HELD   legend.board.118x30
HELD   folds.board.118x30.total
HELD   roadblocks.board.118x30.rows
HELD   roadblocks.board.118x30.rule
HELD   ahead.board.118x30
HELD   threads.board.118x30.absent
HELD   rows.board.80x24
HELD   stage_rows.board.80x24
HELD   logs.board.80x24
HELD   width.board.80x24
HELD   legend.board.80x24
HELD   folds.board.80x24.total
HELD   roadblocks.board.80x24.rows
HELD   roadblocks.board.80x24.rule (80: right part dropped, width 80)
HELD   ahead.board.80x24
HELD   threads.board.80x24.absent
HELD   rows.lens_acme.196x62
HELD   stage_rows.lens_acme.196x62
HELD   logs.lens_acme.196x62
HELD   width.lens_acme.196x62
HELD   legend.lens_acme.196x62
HELD   folds.lens_acme.196x62.total
HELD   roadblocks.lens_acme.196x62.rows
HELD   roadblocks.lens_acme.196x62.rule
HELD   ahead.lens_acme.196x62
HELD   threads.lens_acme.196x62.sel_none
HELD   rows.lens_acme.194x29
HELD   stage_rows.lens_acme.194x29
HELD   logs.lens_acme.194x29
HELD   width.lens_acme.194x29
HELD   legend.lens_acme.194x29
HELD   folds.lens_acme.194x29.total
HELD   roadblocks.lens_acme.194x29.rows
HELD   roadblocks.lens_acme.194x29.rule
HELD   ahead.lens_acme.194x29
HELD   threads.lens_acme.194x29.absent
HELD   rows.lens_acme.118x30
HELD   stage_rows.lens_acme.118x30
HELD   logs.lens_acme.118x30
HELD   width.lens_acme.118x30
HELD   legend.lens_acme.118x30
HELD   folds.lens_acme.118x30.total
HELD   roadblocks.lens_acme.118x30.rows
HELD   roadblocks.lens_acme.118x30.rule
HELD   ahead.lens_acme.118x30
HELD   threads.lens_acme.118x30.absent
HELD   rows.lens_acme.80x24
HELD   stage_rows.lens_acme.80x24
HELD   logs.lens_acme.80x24
HELD   width.lens_acme.80x24
HELD   legend.lens_acme.80x24
HELD   folds.lens_acme.80x24.total
HELD   roadblocks.lens_acme.80x24.rows
HELD   roadblocks.lens_acme.80x24.rule (80: right part dropped, width 80)
HELD   ahead.lens_acme.80x24
HELD   threads.lens_acme.80x24.absent
HELD   rows.all.196x62
HELD   stage_rows.all.196x62
HELD   logs.all.196x62
HELD   width.all.196x62
HELD   legend.all.196x62
HELD   folds.all.196x62.total
HELD   roadblocks.all.196x62.rows
HELD   roadblocks.all.196x62.rule
HELD   ahead.all.196x62
HELD   threads.all.196x62.sel_none
HELD   rows.all.194x29
HELD   stage_rows.all.194x29
HELD   logs.all.194x29
HELD   width.all.194x29
HELD   legend.all.194x29
HELD   folds.all.194x29.total
HELD   roadblocks.all.194x29.rows
HELD   roadblocks.all.194x29.rule
HELD   ahead.all.194x29
HELD   threads.all.194x29.absent
HELD   rows.all.118x30
HELD   stage_rows.all.118x30
HELD   logs.all.118x30
HELD   width.all.118x30
HELD   legend.all.118x30
HELD   folds.all.118x30.total
HELD   roadblocks.all.118x30.rows
HELD   roadblocks.all.118x30.rule
HELD   ahead.all.118x30
HELD   threads.all.118x30.absent
HELD   rows.all.80x24
HELD   stage_rows.all.80x24
HELD   logs.all.80x24
HELD   width.all.80x24
HELD   legend.all.80x24
HELD   folds.all.80x24.total
HELD   roadblocks.all.80x24.rows
HELD   roadblocks.all.80x24.rule (80: right part dropped, width 80)
HELD   ahead.all.80x24
HELD   threads.all.80x24.absent
HELD   rows.retro.196x62
HELD   stage_rows.retro.196x62
HELD   logs.retro.196x62
HELD   width.retro.196x62
HELD   legend.retro.196x62
HELD   folds.retro.196x62.total
HELD   rows.retro.194x29
HELD   stage_rows.retro.194x29
HELD   logs.retro.194x29
HELD   width.retro.194x29
HELD   legend.retro.194x29
HELD   folds.retro.194x29.total
HELD   rows.retro.118x30
HELD   stage_rows.retro.118x30
HELD   logs.retro.118x30
HELD   width.retro.118x30
HELD   legend.retro.118x30
HELD   folds.retro.118x30.total
HELD   rows.retro.80x24
HELD   stage_rows.retro.80x24
HELD   logs.retro.80x24
HELD   width.retro.80x24
HELD   legend.retro.80x24
HELD   folds.retro.80x24.total
HELD   threads.project.196x62.sel_e6
HELD   threads.all.196x62.sel_e6
HELD   retro.rule.194x29
HELD   retro.facts.194x29
HELD   retro.blocks
HELD   retro.log_back absent 194x29
HELD   retro head right 194x29
HELD   retro.rule.196x62
HELD   retro.facts.196x62
HELD   retro.blocks_196
HELD   retro.log_back
HELD   retro head right 196x62
HELD   finished line all 194x29
HELD   rows_by_fold_sel_s3_80
HELD   search.project.rows
HELD   search.project.first_selectable
HELD   search.project.height
HELD   search.project.bar
HELD   search.board.rows
HELD   search.board.first_selectable
HELD   search.board.height
HELD   search.board.bar
HELD   search.no_match keeps stage frame
HELD   literal.painted_40
HELD   literal.controls
HELD   literal.long
HELD   no-stages byte identical 196x62
HELD   no-stages byte identical 118x30
HELD   no-stages with query byte identical

229/229 held
```

### 2. Layer 0 — ownerless, colours, cells, hostile, caps, `no stage` (`check_views2.py`): 47 held / 0

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /tmp/g3impl/check_views2.py   # copy in evidence/e4-impl-harness/check_views2.py
HELD   ownerless.row_196
HELD   ownerless counted 196
HELD   ownerless.row_118
HELD   ownerless counted 118
HELD   ownerless.row_80
HELD   ownerless counted 80
HELD   thread ownerless reads sin responsable
HELD   stage_info p-portal states
HELD   stage tone s1
HELD   stage tone s2
HELD   stage tone s3
HELD   stage tone s4
HELD   stage_cells s3 196 start/end
HELD   today cell blank in s3
HELD   s3 ▲ glyph in over
HELD   clip ◂ left
HELD   clip ▸ right
HELD   no bar for undated n
HELD   no bar for undated m
HELD   overrun q2 194 cells
HELD   overrun plan bar reached
HELD   closed on plan end draws no ┅
HELD   hostile frame renders
HELD   stage no start: no bar, label kept
HELD   end 2026-13-40: no bar and blank chip
HELD   hostile tasks still drawn
HELD   hostile multi renders
NOTE   entry at 'nope' never reaches views: project_entries skips it (finding)
HELD   caps.thread.lines
HELD   caps.thread.more
HELD   caps.thread.first_kept/last
HELD   caps.retro.rows
HELD   caps.retro.read_back
HELD   AHEAD all past
HELD   no stage row after the last stage's rows
HELD   no-stage task row selectable
HELD   project without stages draws no no-stage row
HELD   hostile literal painted with 1 trailing backslash

37/37 held
HELD   hostile: no doubled backslash anywhere (focus=p-portal)
HELD   hostile head/chip literal (focus=p-portal)
HELD   hostile: no doubled backslash anywhere (focus=None)
HELD   hostile head/chip literal (focus=None)
HELD   hostile retro: RETRO rule/facts/rows/read-back literal
HELD   hostile finished line literal
HELD   multi window still starts 2026-11-15
HELD   resolved roadblock straddling the edge: run from cell 0, no △
HELD   open roadblock opened before the window: ━ from cell 0, no ▲
HELD   project chip still counts the out-of-window entry

10/10 held
```

### 3. Through the app (`run_test` pilot, keys) (`check_app.py`): 68 held / 0

Open board, `F` cycle, `↓`/`↑`/`j`/`k` walk and clamp, THREAD switch on e6, `#` picker → `# acme`
(chip, rows, `F` cycle, `esc` order with `stage_sel` reset), lens ids in the row map, heal at 80×24
and in `* every board` fold 4, `<`/`>` moves, refusals, undo, save failure rollback, no-stages board
(shipped keys, `<` refusal, `F`), scrolling an off-screen selection, a scope that becomes staged, `E`
with `stage_sel` unchanged.

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /tmp/g3impl/check_app.py   # copy in evidence/e4-impl-harness/check_app.py
HELD   AT-5721 open board head
HELD   AT-5721 rows.board.196x62
HELD   key_counts.board.196x62
HELD   stage_sel None at start
HELD   F focuses Portal Acme
HELD   rows.project.196x62 via F
HELD   stage_rows.project.196x62
HELD   selection.walk_project_196x62_first4
HELD   task row mirrors selected_task_id
HELD   ↑ to a task row sets selected_task_id
HELD   stage row clears selected_task_id
HELD   ↑ at first row stays
HELD   j walks to the last open roadblock and clamps
HELD   selecting e6 switches THREAD to sel_e6
HELD   k back to e4
HELD   F moves focus to App móvil
HELD   next F clears focus
HELD   # opens the tag picker from the stage gantt
HELD   lens acme on
HELD   lens: stage_sel None
HELD   lens head chip
HELD   rows.lens_acme.194x29
HELD   F cycles on # acme
HELD   esc clears search, then focus, then leaves lens; stage_sel None each
HELD   stage_rows.lens_acme.194x29
HELD   lens task selected: fold 2 draws its stage's tasks, so it stays
HELD   stage_rows.lens_acme.196x62
HELD   selecting ops:t-mesa sets selected_task_id
HELD   < on a foreign lens row refuses and writes nothing
HELD   E keeps stage_sel (lens_stage_o2)
NOTE   E refused in a lens by incG2's _board_wide_refusal (strip not opened)
HELD   E keeps stage_sel (lens_entry_o_e2)
NOTE   E refused in a lens by incG2's _board_wide_refusal (strip not opened)
HELD   E keeps stage_sel (lens_task_t_mesa)
NOTE   E refused in a lens by incG2's _board_wide_refusal (strip not opened)
HELD   < t-pagos -> s2
HELD   status line says moved
HELD   undo entry
HELD   saved Task.stage field s2, no extra stage
HELD   u restores s3
HELD   > t-pagos -> s4
HELD   first stage refuses
HELD   last stage refuses
HELD   no stage group drawn
HELD   no-stage task reachable
HELD   < from no stage refuses
HELD   > from no stage -> s1
HELD   u -> None and no stage key saved
HELD   save failure rolls back
HELD   key_counts.project.80x24
HELD   selection.heal task_t_pagos_80x24
HELD   80x24 no THREAD
HELD   selection.heal entry_gone -> None
HELD   no stages: stage_sel None, rows empty
HELD   no stages: shipped head
HELD   ↓ moves selected_task_id as shipped
HELD   no stages: < refuses
HELD   no stages: F cycles visible projects
HELD   all 80x24 keeps AHEAD/roadblocks/finished line (scrolls)
HELD   selection.heal stage_s1_all_194x29_fold4
HELD   F on every board cycles the 4 staged projects
HELD   retro read back via lens focus
HELD   stage_rows.retro.194x29

60/60 held
HELD   off-screen selected roadblock row scrolled into view
HELD   back up: first stage row in view

2/2 held
HELD   no-stage board draws the shipped head
HELD   no stages: esc clears search then focus as shipped, stage_sel None, rows empty
HELD   a scope that becomes staged draws the stage frame on the next refresh

3/3 held
HELD   E opens the strip with stage_sel unchanged (stage_s3)
HELD   E opens the strip with stage_sel unchanged (open_e4)
HELD   E with no row selected: stage_sel None

3/3 held
```

### 4. Timing (`perf.py`) — not an example; recorded for the reviewer

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python /tmp/g3impl/perf.py   # copy in evidence/e4-impl-harness/perf.py
fixture 16 ms/frame
500 open roadblocks 575 ms/frame
```

### 5. Law guards (the owner's test scope)

```
$ HOME=$(mktemp -d) /home/javierg/github/taskboard/.venv/bin/python -m pytest -q -p no:cacheprovider \
    tests/test_markup_census.py tests/test_markup_sites.py tests/test_keymap.py tests/test_readme.py \
    tests/test_colour_budget_app.py tests/test_hygiene.py
FAILED tests/test_markup_census.py::test_TC_401_no_textual_sink_takes_a_markup_str
FAILED tests/test_markup_census.py::test_TC_402_every_exemption_names_one_live_site
FAILED tests/test_keymap.py::test_the_readme_keybinding_table_matches_the_seat
FAILED tests/test_colour_budget_app.py::test_TC_203_the_key_bar_wears_bright_keys_and_muted_words
4 failed, 69 passed in 114.85s (0:01:54)
```

All four are the re-baselines §6 lists outside my files (F3). The census passes once its exemption is
re-keyed (no second sink):

```
$ HOME=$(mktemp -d) python - <<EOF   # swap the refresh_view EXEMPT key, call TC-401/402
test_TC_401_no_textual_sink_takes_a_markup_str passes with the re-keyed exemption
test_TC_402_every_exemption_names_one_live_site passes with the re-keyed exemption
```

New census key (slice unit 29): `('app.py', 'TaskboardApp.refresh_view', 'update', 'content <- render_view(self.view_mode, self.board, self.show_archived, self.selected_task_id, width=w, height=h, line_map=self._line_map, presentation=self.kanban_presentation, tick=_RENDER_TICK, kanban_sort=self.kanban_sort, kanban_group=self.kanban_group, kanban_collapsed=self.kanban_collapsed, kanban_focus=self.focused_project_id, gantt_focus=self.focused_project_id, gantt_previous=self._gantt_previous, lanes_presentation=self.lanes_presentation, focus_presentation=self.focus_presentation, search_query=self.search_query, team_state=self.team_state, team_filter=self.team_filter, setup_state=self._setup_state, stage_sel=self.stage_sel, stage_rows=stage_rows)')`.

Windows key names (LLR-5729.9), in the venv: `[_character_to_key(ch) for ch in "#FE3<>"]` →
`['number_sign', 'F', 'E', '3', 'less_than_sign', 'greater_than_sign']`; `palette_commands("gantt")`
lists `# Tags`, `F Focus`, `E Entry`, `< Stage−`, `> Stage+` (held).

## Deviations from the graph

- D1. New helpers not in the graph: `stage_order(project)` (public; shared by `_stage_proj` and
  `action_stage_move`), `_StageProj`/`_stage_proj` (one read of a project's stages, entries, roadblocks
  and tasks per frame), `_stage_board_chip`, `_stage_summary`, `_stage_grow`, `_stage_title`,
  `_stage_mark`, `_stage_hue`, `_stage_cut`, `_plain_line`, `_stage_fit_row`, `_finish_date`,
  `_roadblock_order`, `_follow_words`, `_owner_text`/`_owner_display`/`_person_name`, `_log_run`/`_log_put`;
  app: `_mirror_stage_sel`.
- D2. Signatures differ from the graph's `in:` lines: `_stage_gantt_rows(projs, board, ax, geo, …, tids)`,
  `_log_rows(projs, ax, geo, …, sel, today)`, `_log_cells(ax, sp, items)`, `_log_block_marks(cells, ax, rb,
  follows, today)`, `_roadblock_rows`/`_thread_lines` take `people`, `_retro_rows(board, sp, width,
  height, sel, rows, top, today)`, `_stage_state(…, opens=None)` (open roadblocks read once per project,
  same answer as `entries.stage_blocked`). `_stage_cells`' `today`/`state` and `_stage_scope`'s
  `show_archived` are kept for the graph signature but unused.
- D3. `_select_first` in the stage mode only mirrors `stage_sel` to `selected_task_id`; the heal
  (`_stage_sel_reset`) runs in `refresh_view` right after each render against the FRESH row map, with at
  most two repaints (E3-G3-14 addendum). Healing inside `_select_first` would use a stale or empty map and
  clear a selection set before the first paint. Edge `_select_first → _stage_sel_reset` not taken.
- D4. The finished lines sit BEFORE the blank row and THREAD (LLR-5728.2's section order); the prototype
  capture `all-196x62` draws the finished line after THREAD.
- D5. `▌` board mark on every project row while a lens is on, a focused one included (prototype rule;
  `rows.retro.*` carries it); Definitions say no mark for a focused project. Example wins (E3-G3-15 still
  open for a ruling).
- D6. Stage head chip drawn by `_stage_board_chip` (the shipped `board_chip` layout with literal words):
  same bytes for plain names, one `\` for a hostile trailing one (LLR-5729.3). In a lens with a focus the
  chip is the lens chip (the board in scope's label); `headers.retro.head_196` shows the project's
  board chip (`Comercial`) — the title/right thresholds hold.
- D7. OPEN ROADBLOCKS rule below ~95 columns drops its right part so the rule is exactly the width
  (LLR-5728.3); `roadblocks.*.80x24.rule` in examples.json is 95 cells at 80 columns (prototype overflow).
  The title part matches; the requirement's width law was taken over the example.
- D8. Stage bar tone `late` is the project hue (Definitions); the prototype paints it `over`. No late
  stage in the fixture.
- D9. LOG and project chips count the roadblock/note/task entries only (follow-up/resolution entries are
  children), matching `logs.*` (2/2/3, 7) and `counts.project.entries` 7.
- D10. Roadblock order for followed roadblocks is ascending days to next (Definitions; the prototype sorts
  descending — identical on the fixture). THREAD's `◇ next follow-up` only for a next date today or
  later.
- D11. `no stage` group (R-E3-5, LLR-5721.7): header `  · no stage` in `dim`, not selectable; its open
  tasks are selectable task rows; it folds like a non-done stage (drawn at folds 0–1; at fold 2 only when
  the selected task is in it; else ` <N>▸`). Done stage-less tasks are not drawn. Under a `/` query its
  matching tasks count toward drawing the project.
- D12. `action_stage_move` is a no-op outside the gantt (bindings are global); in the stage mode a task
  whose project has no stages also refuses `This task's project has no stages.`; refusal/warning title
  `Stage` (unspecified).

## Findings for the conductor

- F1. LLR-5729.4 "an entry with `at` `"nope"` … the project chip still counts it" cannot hold:
  `entries.project_entries` (I-G2-1, the only reader) skips an entry with an unreadable `at`, so the view
  never sees it — it raises nothing and draws no mark, but it is not counted.
- F2. LLR-5727.9 lens targets: incG2's `action_entry_strip` refuses `E` in any lens
  (`_board_wide_refusal("Entry")`), so for `lens_stage_o2`, `lens_entry_o_e2`, `lens_task_t_mesa` and
  `closed_retro` the strip does not open (`stage_sel` stays unchanged — held). Outside a lens `E` opens
  with `stage_sel` unchanged (held). Not changed: incG2's slice.
- F3. RED until re-baselined outside my files: README key table (`<` Stage−, `>` Stage+; unit 27) →
  `test_the_readme_keybinding_table_matches_the_seat`; `KEYBAR_BASE` gantt `more` snapshots (unit 28) →
  TC-203; census EXEMPT key (unit 29, text above) → TC-401/402; `len(KEYMAP)` is now 73 (was 71) for
  `tests/test_quick_add.py` (unit 28, not run — outside the owner's scope).
- F4. LLR-5723.4's "entry dated 2026-10-01 … before the window starting 2026-11-15" is reachable only in a
  multi-project scope (LLR-5721.2 fits a single project's window to every entry, so that entry moves the
  start). Verified in a multi-project scope (held).
- F5. Pathological size: 500 OPEN roadblocks in one project draw 1,000+ rows (no cap is required for LOG
  lanes or OPEN ROADBLOCKS) at ~580 ms per frame; the fixture frame is ~16 ms.

## git diff --stat

```
 taskboard/app.py    |  224 +++++++++--
 taskboard/keymap.py |    6 +
 taskboard/views.py  | 1083 ++++++++++++++++++++++++++++++++++++++++++++++++++-
 3 files changed, 1286 insertions(+), 27 deletions(-)
```
(plus the untracked evidence: this file and `evidence/e4-impl-harness/` — the harness and its outputs)
