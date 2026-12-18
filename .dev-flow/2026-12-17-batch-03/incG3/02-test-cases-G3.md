# Test cases — incG3, the gantt with stages and the log band, variant A (batch 2026-12-17-batch-03)

Requirements: `incG3/01-requirements.md` (US-5703, HLR-5721..5729, LLR-5721.1..5729.9).
Examples: `incG3/examples/examples.json` (every expected value is read from it or computed
from it in the test; nothing is counted by hand). Fixture: `tests/stage_gantt_fixture.py`
(the three-board fixture of `prototypes/stages/common.py`, written in the product's stored
shape: `stages`/`state`/`closed`, `Task.stage`, flat incG2 entries).

Test files:
- `tests/test_stage_gantt_frame.py` — HLR-5721, HLR-5722, HLR-5723, HLR-5728.
- `tests/test_stage_gantt_lower.py` — HLR-5724, HLR-5725, HLR-5726, HLR-5727 (frame parts).
- `tests/test_stage_gantt_keys.py` — HLR-5729, LLR-5721.6/.7, LLR-5727.2/.7/.8/.9.

Every test drives the real `TaskboardApp` (`app.run_test` at 196×62, 194×29, 118×30, 80×24)
except TC-6412 and TC-6419, which read the key seat at layer 0.

`requirement/n | example id | test name | full or partial`

| case | example id | test | cover |
|---|---|---|---|
| HLR-5721/1 | `headers.board`, `ruler_project_196`, `rows.board.196x62`, `rows.project.196x62` | `test_AT_5721_HLR_5721_the_stage_gantt_and_the_shipped_fallback` | full |
| HLR-5721/2 | no-stage board, shipped `render_gantt` | `test_TC_6384_LLR_5721_4_no_stage_board_is_the_shipped_gantt_byte_for_byte` | full |
| LLR-5721.1/1 | `headers.{project,board,lens_acme,all,retro}.title/right` | `test_TC_6381_LLR_5721_1_head_title_right_and_lens_chip` | full |
| LLR-5721.1/2 | `headers.lens_acme.chip`, `headers.all.chip` | `test_TC_6381_LLR_5721_1_head_title_right_and_lens_chip` | full |
| LLR-5721.2/1 | `axes.project.{196,194,118,80}.tc/goal_cells` | `test_TC_6382_LLR_5721_2_axis_fitted_to_stages_entries_goals_and_today` | full |
| LLR-5721.2/2 | `axes.all.196` | `test_TC_6382_LLR_5721_2_axis_fitted_to_stages_entries_goals_and_today` | partial (start and scale pinned by the today and goal cells; the window end `hi` is not visible in the frame) |
| LLR-5721.3/1 | `rows.project.{196x62,194x29,118x30,80x24}` | `test_TC_6383_LLR_5721_3_project_stage_and_task_rows` | full |
| LLR-5721.3/2 | `rows.all.194x29` | `test_TC_6383_LLR_5721_3_project_stage_and_task_rows` | full |
| LLR-5721.3/3 | `counts.project` | `test_TC_6383_LLR_5721_3_project_stage_and_task_rows` | full |
| LLR-5721.4/1 | no-stage board 196×62 / 118×30 vs `render_gantt` (plain, spans, line map) | `test_TC_6384_LLR_5721_4_no_stage_board_is_the_shipped_gantt_byte_for_byte` | full |
| LLR-5721.4/2 | `legend_raw` absent, no LOG rule | `test_TC_6384_LLR_5721_4_no_stage_board_is_the_shipped_gantt_byte_for_byte` | full |
| LLR-5721.4/3 | `/pagos` shipped filtered frame and bar | `test_TC_6384_LLR_5721_4_no_stage_board_is_the_shipped_gantt_byte_for_byte` | full |
| LLR-5721.4/4 | `render_view(..., stage_rows=)` left empty | `test_TC_6384_LLR_5721_4_no_stage_board_is_the_shipped_gantt_byte_for_byte` | full |
| LLR-5721.4/5 | focused stage-less App móvil → shipped frame | `test_TC_6415_LLR_5721_4_fallback_guards_focus_and_next_refresh` | full |
| LLR-5721.4/6 | a scope that becomes staged → stage frame on the next refresh | `test_TC_6415_LLR_5721_4_fallback_guards_focus_and_next_refresh` | partial (the stages are written into the model by the test, not by incG1's editor) |
| LLR-5721.5/1 | `ruler_project_196` | `test_TC_6480_LLR_5721_5_ruler_and_goal_marks` | full |
| LLR-5721.5/2 | `axes.project.*.goal_cells` (hue) | `test_TC_6480_LLR_5721_5_ruler_and_goal_marks` | full |
| LLR-5721.6/1 | `↓`/`↑` move `selected_task_id` | `test_TC_6481_LLR_5721_6_shipped_keys_off_the_stage_mode` | partial (moves and returns; the exact `nav_model` order is not recomputed) |
| LLR-5721.6/2 | `F` cycles `board.visible_projects` then off | `test_TC_6481_LLR_5721_6_shipped_keys_off_the_stage_mode` | full |
| LLR-5721.6/3 | `esc` clears search then focus | `test_TC_6481_LLR_5721_6_shipped_keys_off_the_stage_mode` | full |
| LLR-5721.6/4 | `stage_sel` None, row map empty after each key | `test_TC_6481_LLR_5721_6_shipped_keys_off_the_stage_mode` | full |
| LLR-5721.7/1 | App móvil `t-push` under `no stage` after the last stage | `test_TC_6492_LLR_5721_7_no_stage_group_and_its_move` | full |
| LLR-5721.7/2 | `>` → first stage by start (`stage_info.p-app`) | `test_TC_6492_LLR_5721_7_no_stage_group_and_its_move` | full |
| LLR-5721.7/3 | no `no stage` row without unstaged tasks or stages | `test_TC_6493_LLR_5721_7_no_group_without_unstaged_tasks_or_stages` | full |
| HLR-5722/1 | `stage_info.p-portal`, `rows.project.194x29`, `stage_cells.retro.194.q2` | `test_AT_5722_HLR_5722_stage_colour_and_overrun` | full |
| LLR-5722.1/1 | `stage_info.p-portal.s1..s4` | `test_TC_6385_LLR_5722_1_stage_glyph_chip_and_name_tones` | full |
| LLR-5722.1/2 | `stage_info.p-app.m1`, `stage_info.o-acme.o2` | `test_TC_6385_LLR_5722_1_stage_glyph_chip_and_name_tones` | full |
| LLR-5722.2/1 | `stage_cells.project.196.s3` in `over` | `test_TC_6386_LLR_5722_2_stage_bar_cells_tones_clip_and_today` | full |
| LLR-5722.2/2 | s1 `reached`, s4 `blue` | `test_TC_6386_LLR_5722_2_stage_bar_cells_tones_clip_and_today` | full |
| LLR-5722.2/3 | `axes.project.196.tc` crossing s3 | `test_TC_6386_LLR_5722_2_stage_bar_cells_tones_clip_and_today` | full |
| LLR-5722.2/4 | `◂` before the window, `▸` after it | `test_TC_6386_LLR_5722_2_stage_bar_cells_tones_clip_and_today` | full |
| LLR-5722.2/5 | missing / unparsable start or end → no bar | `test_TC_6414_LLR_5729_4_hostile_stage_and_entry_values` | full |
| LLR-5722.3/1 | `stage_cells.retro.194.q2.overrun_cells`, `overrun.c-q4.q2`, `rows.retro.194x29` | `test_TC_6387_LLR_5722_3_overrun_run_and_close_in_soon` | full |
| LLR-5722.3/2 | closed on / before plan end → no `┅` | `test_TC_6416_LLR_5722_3_no_overrun_when_closed_on_or_before_plan` | full |
| HLR-5723/1 | `logs.project.196x62`, `logs.all.194x29` | `test_AT_5723_HLR_5723_the_log_band` | full |
| LLR-5723.1/1 | `logs.project.196x62.rule/rows` | `test_TC_6388_LLR_5723_1_log_rule_rows_and_lanes` | full |
| LLR-5723.1/2 | `logs.all.194x29.rows` | `test_TC_6388_LLR_5723_1_log_rule_rows_and_lanes` | full |
| LLR-5723.2/1 | `logs.project.196x62.rows[0..2]` glyphs and tones | `test_TC_6389_LLR_5723_2_closed_entry_marks_and_tones` | full |
| LLR-5723.2/2 | a note on e3's resolution day wins | `test_TC_6389_LLR_5723_2_closed_entry_marks_and_tones` | full |
| LLR-5723.3/1 | `logs.project.196x62.rows[3]`, `rows[4]` (tones, chips) | `test_TC_6390_LLR_5723_3_open_roadblock_lanes` | full |
| LLR-5723.3/2 | `cuts.log_lane_fit_23`, `cuts.log_lane_fit_13` | `test_TC_6390_LLR_5723_3_open_roadblock_lanes` | full |
| LLR-5723.4/1 | a note before the window: no mark, counted | `test_TC_6391_LLR_5723_4_entries_outside_the_window` | full |
| LLR-5723.4/2 | a resolved roadblock straddling the edge | `test_TC_6391_LLR_5723_4_entries_outside_the_window` | full |
| LLR-5723.4/3 | an open roadblock opened before the window | `test_TC_6391_LLR_5723_4_entries_outside_the_window` | full |
| HLR-5724/1 | `roadblocks.project.*`, `roadblocks.all.194x29` | `test_AT_5724_HLR_5724_open_roadblocks` | full |
| LLR-5724.1/1 | `roadblocks.project.196x62.rule/order` | `test_TC_6392_LLR_5724_1_rule_order_and_none_open` | full |
| LLR-5724.1/2 | `roadblocks.all.194x29.order`, `stage_rows.all.194x29` | `test_TC_6392_LLR_5724_1_rule_order_and_none_open` | full |
| LLR-5724.1/3 | `   none open` in `dim` (App móvil) | `test_TC_6392_LLR_5724_1_rule_order_and_none_open` | full |
| LLR-5724.2/1 | `roadblocks.project.196x62.rows` and tones | `test_TC_6393_LLR_5724_2_wide_rows_follow_up_cell_and_last_note` | full |
| LLR-5724.2/2 | `roadblocks.all.196x62.rows`, `roadblock_fields.o-e2.stakeholders` | `test_TC_6393_LLR_5724_2_wide_rows_follow_up_cell_and_last_note` | full |
| LLR-5724.2/3 | `cuts.title_fit_40` | `test_TC_6393_LLR_5724_2_wide_rows_follow_up_cell_and_last_note` | full |
| LLR-5724.3/1 | `ownerless.row_196/118/80` | `test_TC_6394_LLR_5724_3_ownerless_roadblock_sin_responsable` | full |
| LLR-5724.3/2 | `headers.project.right` (still counted) | `test_TC_6394_LLR_5724_3_ownerless_roadblock_sin_responsable` | full |
| LLR-5724.4/1 | `roadblocks.project.118x30/80x24.rows`, `cuts.title_fit_26` | `test_TC_6395_LLR_5724_4_narrow_column_sets` | full |
| LLR-5724.4/2 | `roadblocks.all.118x30/80x24.rows`, `ownerless.row_80`, widths | `test_TC_6417_LLR_5724_4_narrow_rows_padded_and_ownerless_80` | full |
| HLR-5725/1 | `ahead.project.*`, `ahead.all.196x62` | `test_AT_5725_HLR_5725_the_ahead_line` | full |
| LLR-5725.1/1 | `ahead.project.196x62` | `test_TC_6396_LLR_5725_1_ahead_events_and_order` | full |
| LLR-5725.1/2 | `ahead.all.196x62` (no finished project) | `test_TC_6396_LLR_5725_1_ahead_events_and_order` | full |
| LLR-5725.1/3 | silent e4 absent (`roadblock_fields.e4.text`) | `test_TC_6396_LLR_5725_1_ahead_events_and_order` | full |
| LLR-5725.2/1 | `ahead.project.118x30`, `ahead.project.80x24` | `test_TC_6397_LLR_5725_2_ahead_fit_and_empty` | full |
| LLR-5725.2/2 | no piece past `width - 1` at four widths | `test_TC_6397_LLR_5725_2_ahead_fit_and_empty` | full |
| LLR-5725.2/3 | all events past → ` AHEAD ` padded | `test_TC_6397_LLR_5725_2_ahead_fit_and_empty` | full |
| HLR-5726/1 | `threads.project.196x62`, 194×29 none | `test_AT_5726_HLR_5726_the_thread` | full |
| LLR-5726.1/1 | `threads.project.196x62.sel_none[0]` | `test_TC_6398_LLR_5726_1_thread_pick_and_header` | full |
| LLR-5726.1/2 | `threads.project.196x62.sel_e6` | `test_TC_6398_LLR_5726_1_thread_pick_and_header` | full |
| LLR-5726.1/3 | `threads.all.196x62.sel_none` | `test_TC_6398_LLR_5726_1_thread_pick_and_header` | full |
| LLR-5726.2/1 | `sel_none[1:5]` and tones | `test_TC_6399_LLR_5726_2_thread_fact_lines` | full |
| LLR-5726.2/2 | `sel_e6[3]` | `test_TC_6398_LLR_5726_1_thread_pick_and_header` | full |
| LLR-5726.2/3 | resolved thread ends `✓` in `done` (`retro.facts[1]`, `retro.blocks`) | `test_TC_6399_LLR_5726_2_thread_fact_lines` | full |
| LLR-5726.3/1 | `threads.project.196x62.sel_none[5]` and tones | `test_TC_6400_LLR_5726_3_stakeholder_lines` | full |
| LLR-5726.3/2 | `threads.all.196x62.sel_none[3]` | `test_TC_6400_LLR_5726_3_stakeholder_lines` | full |
| LLR-5726.3/3 | `opened · owner sin responsable` | `test_TC_6400_LLR_5726_3_stakeholder_lines` | full |
| LLR-5726.3/4 | unknown handle draws no line | `test_TC_6400_LLR_5726_3_stakeholder_lines` | full |
| LLR-5726.4/1 | no THREAD at 194×29, 118×30, 80×24 | `test_TC_6482_LLR_5726_4_no_thread_below_45_rows` | full |
| LLR-5726.5/1 | `caps.thread` | `test_TC_6483_LLR_5726_5_thread_keeps_the_8_latest_follow_ups` | full |
| LLR-5726.5/2 | `caps.fixture_unchanged.thread_e4` | `test_TC_6400_LLR_5726_3_stakeholder_lines` | full |
| HLR-5727/1 | `scopes.lens_acme`, `scopes.all`, `retro.*`, `search.project.rows` | `test_AT_5727_HLR_5727_scope_and_finished_project` | full |
| LLR-5727.1/1 | `scopes.{board,lens_acme,all,project}.active_names`, `▌` marks | `test_TC_6401_LLR_5727_1_scope_from_the_view_state` | full |
| LLR-5727.1/2 | focused stage-less project → shipped frame | `test_TC_6415_LLR_5721_4_fallback_guards_focus_and_next_refresh` | full |
| LLR-5727.1/3 | archived project never in scope | `test_TC_6401_LLR_5727_1_scope_from_the_view_state` | full |
| LLR-5727.2/1 | Desarrollo `F` (`scopes.board.active`) | `test_TC_6402_LLR_5727_2_F_cycles_the_staged_projects_then_off` | full |
| LLR-5727.2/2 | `# acme` `F` (`scopes.lens_acme.active`) | `test_TC_6402_LLR_5727_2_F_cycles_the_staged_projects_then_off` | full |
| LLR-5727.3/1 | finished line (`retro.project/board/finished_md`) and tones | `test_TC_6403_LLR_5727_3_finished_project_in_a_multi_project_scope` | full |
| LLR-5727.3/2 | no Campaña Q4 gantt / LOG / roadblock row | `test_TC_6403_LLR_5727_3_finished_project_in_a_multi_project_scope` | full |
| LLR-5727.3/3 | all-finished scope → no active row | `test_TC_6403_LLR_5727_3_finished_project_in_a_multi_project_scope` | full |
| LLR-5727.4/1 | `headers.retro.right`, `retro.rule`, `retro.facts` | `test_TC_6404_LLR_5727_4_retro_head_rule_and_facts` | full |
| LLR-5727.4/2 | 194×29 RETRO with `folds.retro.194x29.chosen` | `test_TC_6404_LLR_5727_4_retro_head_rule_and_facts` | full |
| LLR-5727.5/1 | `retro.blocks`, `retro.blocks_196` | `test_TC_6405_LLR_5727_5_retro_rows_and_the_log_read_back` | full |
| LLR-5727.5/2 | `retro.log_back`, `retro_log_back_count` | `test_TC_6405_LLR_5727_5_retro_rows_and_the_log_read_back` | full |
| LLR-5727.5/3 | no read-back below 45 rows | `test_TC_6405_LLR_5727_5_retro_rows_and_the_log_read_back` | full |
| LLR-5727.6/1 | `search.project.rows` | `test_TC_6406_LLR_5727_6_search_filters_only_task_rows` | full |
| LLR-5727.6/2 | `search.board`, `logs.board.196x62.rows` | `test_TC_6406_LLR_5727_6_search_filters_only_task_rows` | full |
| LLR-5727.6/3 | `search.no_match` | `test_TC_6406_LLR_5727_6_search_filters_only_task_rows` | full |
| LLR-5727.6/4 | `search.project.frame_height`, first selectable row | `test_TC_6406_LLR_5727_6_search_filters_only_task_rows` | partial (the requirement's index 6 is computed as `stage_rows.project.196x62[0][0] + 2`; `search.project.first_selectable_row` reads 2 — conflict, see the hand-back) |
| LLR-5727.6/5 | `search.project.hits/total` through `views.filter_bar` | `test_TC_6406_LLR_5727_6_search_filters_only_task_rows` | full |
| LLR-5727.7/1 | `#` opens the tag picker; `acme` → `scopes.lens_acme.active_names` | `test_TC_6484_LLR_5727_7_number_sign_opens_the_tag_picker` | full |
| LLR-5727.7/2 | `stage_sel` reset to None | `test_TC_6484_LLR_5727_7_number_sign_opens_the_tag_picker` | full |
| LLR-5727.8/1 | three `esc`: search, focus, lens | `test_TC_6485_LLR_5727_8_esc_clears_search_then_focus_then_the_lens` | full |
| LLR-5727.8/2 | `stage_sel` None after each | `test_TC_6485_LLR_5727_8_esc_clears_search_then_focus_then_the_lens` | full |
| LLR-5727.9/1 | `selection.e_targets.stage_s3/open_e4`: strip opens, `stage_sel` unchanged | `test_TC_6486_LLR_5727_9_E_keeps_stage_sel_as_its_selection` | full |
| LLR-5727.9/2 | `selection.e_targets.lens_*`, `closed_retro` | `test_TC_6486_LLR_5727_9_E_keeps_stage_sel_as_its_selection` | partial (only `stage_sel` unchanged is asserted: incG2 refuses `E` in a lens, R-E3-7) |
| LLR-5727.9/3 | nothing selected → `stage_sel` None | `test_TC_6486_LLR_5727_9_E_keeps_stage_sel_as_its_selection` | full |
| LLR-5727.10/1 | `caps.retro.rows`, `rows_more` | `test_TC_6487_LLR_5727_10_retro_caps` | full |
| LLR-5727.10/2 | `caps.retro.read_back`, `read_back_more` | `test_TC_6487_LLR_5727_10_retro_caps` | full |
| LLR-5727.10/3 | `caps.fixture_unchanged.read_back/retro_rows` | `test_TC_6405_LLR_5727_5_retro_rows_and_the_log_read_back` | full |
| HLR-5728/1 | `rows.{project,all}.*`, `legend`, `folds.all.80x24` | `test_AT_5728_HLR_5728_folds_and_frame_at_four_sizes` | full |
| LLR-5728.1/1 | `folds.project.194x29` | `test_TC_6407_LLR_5728_1_fold_levels_chosen_in_order` | full |
| LLR-5728.1/2 | `folds.project.80x24` | `test_TC_6407_LLR_5728_1_fold_levels_chosen_in_order` | full |
| LLR-5728.1/3 | `folds.all.194x29`, `rows.all.194x29` | `test_TC_6407_LLR_5728_1_fold_levels_chosen_in_order` | full |
| LLR-5728.1/4 | `rows_by_fold_sel_s3_80["2"]`, fold 2 follows the selected stage | `test_TC_6407_LLR_5728_1_fold_levels_chosen_in_order` | partial (observed at 80×25, where fold 2 is the chosen level) |
| LLR-5728.2/1 | `legend.196`, `legend_raw` (dim) | `test_TC_6408_LLR_5728_2_section_order_gaps_and_pinned_legend` | full |
| LLR-5728.2/2 | `legend.118`, `legend.80` | `test_TC_6408_LLR_5728_2_section_order_gaps_and_pinned_legend` | full |
| LLR-5728.2/3 | `folds.project.194x29.spare` 1, `118x30.spare` 2 | `test_TC_6408_LLR_5728_2_section_order_gaps_and_pinned_legend` | full |
| LLR-5728.2/4 | section order | `test_TC_6408_LLR_5728_2_section_order_gaps_and_pinned_legend` | full |
| LLR-5728.3/1 | 3 scopes × 4 sizes, every line the width | `test_TC_6418_LLR_5728_3_every_line_exactly_the_width` | full |
| LLR-5728.3/2 | `literal.long_400_cut_40` | `test_TC_6418_LLR_5728_3_every_line_exactly_the_width` | full |
| LLR-5728.4/1 | `folds.<scope>.<size>.chosen` (20) | `test_TC_6410_LLR_5728_4_folds_rows_and_heights_for_five_scopes` | full |
| LLR-5728.4/2 | `rows.<scope>.<size>` (20) | `test_TC_6410_LLR_5728_4_folds_rows_and_heights_for_five_scopes` | partial for `retro` (its project row is accepted with or without the `▌` mark: E3-G3-15 open), full otherwise |
| LLR-5728.4/3 | `folds.*.frame_rows/total_rows/scrolls` (20) | `test_TC_6410_LLR_5728_4_folds_rows_and_heights_for_five_scopes` | full |
| LLR-5728.5/1 | 80×24 stage folds ` <N>▸` (N from `rows.project.196x62`) | `test_TC_6488_LLR_5728_5_fold_marks` | full |
| LLR-5728.5/2 | 194×29 done stages ` <N>▸` | `test_TC_6488_LLR_5728_5_fold_marks` | full |
| LLR-5728.5/3 | `* every board` 194×29 ` ✓<D>` (D from `stage_info`) | `test_TC_6488_LLR_5728_5_fold_marks` | full |
| LLR-5728.6/1 | `folds.all.80x24`, `roadblocks.all.80x24.rows`, `ahead.all.80x24`, finished line | `test_TC_6409_LLR_5728_6_overflow_keeps_every_row_and_scrolls` | full |
| LLR-5728.6/2 | `folds.project.80x24.frame_rows` | `test_TC_6409_LLR_5728_6_overflow_keeps_every_row_and_scrolls` | full |
| HLR-5729/1 | `stage_rows.project.196x62`, `stage_move.back_from_s3`, `literal.hostile` | `test_AT_5729_HLR_5729_selection_keys_and_markup_safety` | full |
| LLR-5729.1/1 | `stage_rows.project.196x62`, `key_counts`, `selection.walk_project_196x62_first4` | `test_TC_6411_LLR_5729_1_row_map_walk_clamp_and_reverse` | full |
| LLR-5729.1/2 | clamp at both ends, reverse row, `k`/`j` | `test_TC_6411_LLR_5729_1_row_map_walk_clamp_and_reverse` | full |
| LLR-5729.1/3 | `selection.heal.task_t_pagos_80x24`, `stage_s1_all_194x29_fold4` | `test_TC_6411_LLR_5729_1_heal_after_a_fold_or_a_closed_roadblock` | full |
| LLR-5729.1/4 | `selection.heal.entry_gone` | `test_TC_6411_LLR_5729_1_heal_after_a_fold_or_a_closed_roadblock` | partial (the resolution entry is appended in memory by the test, not by incG2's strip) |
| LLR-5729.1/5 | `selected_task_id` mirrors a task row, cleared on others | `test_TC_6411_LLR_5729_1_row_map_walk_clamp_and_reverse` | full |
| LLR-5729.1/6 | `stage_rows.lens_acme.196x62`, `ops:t-mesa` | `test_TC_6411_LLR_5729_1_lens_ids_and_lens_hooks` | full |
| LLR-5729.1/7 | `enter_lens`/`leave_lens` reset, no staged project → None, recompose keeps | `test_TC_6411_LLR_5729_1_lens_ids_and_lens_hooks` | full |
| LLR-5729.1/8 | addendum E3-G3-14: off-screen row scrolled in; healed row repainted reverse | `test_TC_6411_LLR_5729_1_addendum_E3_G3_14_scroll_and_heal_repaint` | full |
| LLR-5729.2/1 | slice unit 25's two `Key` rows and two `Binding`s | `test_TC_6412_LLR_5729_2_exactly_two_stage_move_rows_and_bindings` | full |
| LLR-5729.2/2 | `#`, `F`, `E`, `3` rows unchanged | `test_TC_6412_LLR_5729_2_exactly_two_stage_move_rows_and_bindings` | full |
| LLR-5729.2/3 | `len(KEYMAP)` merged + 2; README `Stage−`/`Stage+` | `test_TC_6412_LLR_5729_2_exactly_two_stage_move_rows_and_bindings` | partial (README by its two labels; the full table law is `tests/test_readme.py`) |
| LLR-5729.2/4 | re-baselined key-bar snapshots derived from the seat | `tests/test_quick_add.py::test_TC_6175_LLR_5669_4_keymap_and_key_bar_unchanged`, `tests/test_colour_budget_app.py` (re-baseline is slice unit 28, the builder's) | partial (gap: not re-baselined by E4) |
| LLR-5729.3/1 | `literal.hostile` on 12 surfaces, `trailing_backslashes_literal` | `test_TC_6413_LLR_5729_3_every_surface_paints_names_literally` | full |
| LLR-5729.3/2 | `literal.controls_in` → `controls_painted_40` | `test_TC_6413_LLR_5729_3_every_surface_paints_names_literally` | full |
| LLR-5729.3/3 | `literal.long_400_cut_40` | `test_TC_6418_LLR_5728_3_every_line_exactly_the_width` | full |
| LLR-5729.3/4 | the markup census accepts the frame | `tests/test_markup_census.py` (law guard, slice unit 29) | partial |
| LLR-5729.4/1 | stage `start` missing | `test_TC_6414_LLR_5729_4_hostile_stage_and_entry_values` | full |
| LLR-5729.4/2 | stage `end` `2026-13-40` | `test_TC_6414_LLR_5729_4_hostile_stage_and_entry_values` | full |
| LLR-5729.4/3 | entry `at` `nope` (multi-project) | `test_TC_6414_LLR_5729_4_hostile_stage_and_entry_values` | partial (no mark and no raise asserted; the chip count is not: I-G2-1's reader drops the entry) |
| LLR-5729.4/4 | entry on stage `ghost` (single project) | `test_TC_6414_LLR_5729_4_hostile_stage_and_entry_values` | full |
| LLR-5729.4/5 | `0001-01-01` in stage s3 start (R-E5-5; project and board scope) | `test_TC_6414_LLR_5729_4_a_date_at_the_edge_of_the_range_never_raises[start-0001-01-01]` | full |
| LLR-5729.4/6 | `9999-12-31` in stage s3 start (R-E5-5; project and board scope) | `test_TC_6414_LLR_5729_4_a_date_at_the_edge_of_the_range_never_raises[start-9999-12-31]` | full |
| LLR-5729.4/7 | `0001-01-01` in stage s3 end (R-E5-5; project and board scope) | `test_TC_6414_LLR_5729_4_a_date_at_the_edge_of_the_range_never_raises[end-0001-01-01]` | full |
| LLR-5729.4/8 | `9999-12-31` in stage s3 end (R-E5-5; project and board scope) | `test_TC_6414_LLR_5729_4_a_date_at_the_edge_of_the_range_never_raises[end-9999-12-31]` | full |
| LLR-5729.4/9 | `0001-01-01` in stage s3 closed (R-E5-5; project and board scope) | `test_TC_6414_LLR_5729_4_a_date_at_the_edge_of_the_range_never_raises[closed-0001-01-01]` | full |
| LLR-5729.4/10 | `9999-12-31` in stage s3 closed (R-E5-5; project and board scope) | `test_TC_6414_LLR_5729_4_a_date_at_the_edge_of_the_range_never_raises[closed-9999-12-31]` | full |
| LLR-5729.4/11 | `0001-01-01` in entry `at` (R-E5-5; project and board scope) | `test_TC_6414_LLR_5729_4_a_date_at_the_edge_of_the_range_never_raises[at-0001-01-01]` | full |
| LLR-5729.4/12 | `9999-12-31` in entry `at` (R-E5-5; project and board scope) | `test_TC_6414_LLR_5729_4_a_date_at_the_edge_of_the_range_never_raises[at-9999-12-31]` | full |
| LLR-5729.5/1 | `stage_move.order` | `test_TC_6420_LLR_5729_5_stage_moves_and_refusals` | full |
| LLR-5729.5/2 | `stage_move.back_from_s3`, `forward_from_s3` | `test_TC_6420_LLR_5729_5_stage_moves_and_refusals` | full |
| LLR-5729.5/3 | `stage_move.from_none` | `test_TC_6420_LLR_5729_5_stage_moves_and_refusals` | full |
| LLR-5729.5/4 | `stage_move.ends` | `test_TC_6420_LLR_5729_5_stage_moves_and_refusals` | full |
| LLR-5729.5/5 | `Task.stage` saved and reloaded, no `extra["stage"]` | `test_TC_6420_LLR_5729_5_stage_moves_and_refusals` | full |
| LLR-5729.5/6 | `stage_move.undo_entry.back_from_s3` | `test_TC_6420_LLR_5729_5_stage_moves_and_refusals` | full |
| LLR-5729.5/7 | `stage_move.foreign` | `test_TC_6420_LLR_5729_5_stage_moves_and_refusals` | full |
| LLR-5729.6/1 | `stage_move.save_failure` | `test_TC_6489_LLR_5729_6_save_failure_rolls_the_move_back` | full |
| LLR-5729.7/1 | `stage_move.no_stages` with a task selected | `test_TC_6490_LLR_5729_7_refused_off_the_stage_mode` | full |
| LLR-5729.7/2 | no task selected → silent | `test_TC_6490_LLR_5729_7_refused_off_the_stage_mode` | full |
| LLR-5729.8/1 | `stage_move.undo_entry.back_from_s3` restored by `u` | `test_TC_6491_LLR_5729_8_undo_restores_the_previous_stage` | full |
| LLR-5729.8/2 | `stage_move.undo_entry.from_none`, no `stage` key saved | `test_TC_6491_LLR_5729_8_undo_restores_the_previous_stage` | full |
| LLR-5729.10/1 | `# acme`, `ops:t-mesa`, `↵` → Operación, `("task", "t-mesa")`, no notice (R-E5-6) | `test_TC_6494_LLR_5729_10_lens_enter_selects_the_task_on_its_board` | full |
| LLR-5729.10/2 | `A` → `↵` (`t-sso`) and `N` → `↵` (first drawn Desarrollo row) from stage row `s1` | `test_TC_6494_LLR_5729_10_agenda_and_list_enter_select_a_drawn_task` | full |
| LLR-5729.10/3 | `<`, `↑` to a stage row, `u` → `t-pagos` in `s3` and selected | `test_TC_6494_LLR_5729_10_undo_and_jump_to_reselect_the_task` | full |
| LLR-5729.10/4 | `jump_to("t-sso")` from stage row `s4`, no notice | `test_TC_6494_LLR_5729_10_undo_and_jump_to_reselect_the_task` | partial (`jump_to` called directly; the details view's link key is its shipped caller) |
| LLR-5729.10/5 | 80×24: `jump_to("t-pagos")` reported once, healed to `s3` | `test_TC_6494_LLR_5729_10_undo_and_jump_to_reselect_the_task` | partial (as /4) |
| LLR-5729.9/1 | palette lists `# Tags`, `F Focus`, `E Entry`, `< Stage−`, `> Stage+` | `test_TC_6419_LLR_5729_9_windows_delivery_and_palette_fallback` | full |
| LLR-5729.9/2 | `_character_to_key` and `XTermParser` yield the seat's names | `test_TC_6419_LLR_5729_9_windows_delivery_and_palette_fallback` | partial (the Windows driver's `KEY_EVENT` path is not run on Linux; the parser it feeds and the mapping are) |

## Amended canon case rows (E4 mutant pass)

Every id of every row of `01-requirements.md` §8 (Amended or superseded canon requirements)
gets its rows here: trace_check does not read §8 at all (its rows open with `**`, which its
definition pattern does not match), so it never flagged them. Each row maps one amended
clause to the test(s) that verify it, read before being cited. Four clauses had no test
and got one in this pass (`test_HLR_107_…`, `test_HLR_209_…`, `test_LLR_5016_3_…`,
`test_HLR_5624_5_…`; each was seen RED with its clause broken in a scratch copy).

| case | example id | test | cover |
|---|---|---|---|
| HLR-101/1 | `axes.project.{196,194,118,80}`, `axes.all.196` (the stage window on the shipped `GanttAxis`/scale `k`) | `test_TC_6382_LLR_5721_2_axis_fitted_to_stages_entries_goals_and_today` | full |
| HLR-101/2 | no-stage board vs the shipped `render_gantt` (window unchanged without a staged project) | `test_TC_6384_LLR_5721_4_no_stage_board_is_the_shipped_gantt_byte_for_byte` | full |
| LLR-101.1/1 | `axes.project.{196,194,118,80}`, `axes.all.196` (the stage window on the shipped `GanttAxis`/scale `k`) | `test_TC_6382_LLR_5721_2_axis_fitted_to_stages_entries_goals_and_today` | full |
| LLR-101.1/2 | no-stage board vs the shipped `render_gantt` (window unchanged without a staged project) | `test_TC_6384_LLR_5721_4_no_stage_board_is_the_shipped_gantt_byte_for_byte` | full |
| LLR-101.2/1 | `axes.project.{196,194,118,80}`, `axes.all.196` (the stage window on the shipped `GanttAxis`/scale `k`) | `test_TC_6382_LLR_5721_2_axis_fitted_to_stages_entries_goals_and_today` | full |
| LLR-101.2/2 | no-stage board vs the shipped `render_gantt` (window unchanged without a staged project) | `test_TC_6384_LLR_5721_4_no_stage_board_is_the_shipped_gantt_byte_for_byte` | full |
| HLR-102/1 | `folds.*.chosen`, `rows_by_fold_sel_s3_80` (the five fold levels, chosen in order) | `test_TC_6407_LLR_5728_1_fold_levels_chosen_in_order` | full |
| HLR-102/2 | `folds.<scope>.<size>`, `rows.<scope>.<size>` (20 frames: no group unfolding, hint or `+N not shown` row) | `test_TC_6410_LLR_5728_4_folds_rows_and_heights_for_five_scopes` | full |
| HLR-102/3 | `rows.all.194x29` (`▲n`/`✓n` on the project span row) | `test_TC_6488_LLR_5728_5_fold_marks` | full |
| HLR-102/4 | no-stage board vs the shipped `render_gantt` (folding unchanged without a staged project) | `test_TC_6384_LLR_5721_4_no_stage_board_is_the_shipped_gantt_byte_for_byte` | full |
| HLR-207/1 | `folds.*.chosen`, `rows_by_fold_sel_s3_80` (the five fold levels, chosen in order) | `test_TC_6407_LLR_5728_1_fold_levels_chosen_in_order` | full |
| HLR-207/2 | `folds.<scope>.<size>`, `rows.<scope>.<size>` (20 frames: no group unfolding, hint or `+N not shown` row) | `test_TC_6410_LLR_5728_4_folds_rows_and_heights_for_five_scopes` | full |
| HLR-207/3 | `rows.all.194x29` (`▲n`/`✓n` on the project span row) | `test_TC_6488_LLR_5728_5_fold_marks` | full |
| HLR-207/4 | no-stage board vs the shipped `render_gantt` (folding unchanged without a staged project) | `test_TC_6384_LLR_5721_4_no_stage_board_is_the_shipped_gantt_byte_for_byte` | full |
| HLR-205/1 | `folds.*.chosen`, `rows_by_fold_sel_s3_80` (the five fold levels, chosen in order) | `test_TC_6407_LLR_5728_1_fold_levels_chosen_in_order` | full |
| HLR-205/2 | `folds.<scope>.<size>`, `rows.<scope>.<size>` (20 frames: no group unfolding, hint or `+N not shown` row) | `test_TC_6410_LLR_5728_4_folds_rows_and_heights_for_five_scopes` | full |
| HLR-205/3 | `rows.all.194x29` (`▲n`/`✓n` on the project span row) | `test_TC_6488_LLR_5728_5_fold_marks` | full |
| HLR-205/4 | no-stage board vs the shipped `render_gantt` (folding unchanged without a staged project) | `test_TC_6384_LLR_5721_4_no_stage_board_is_the_shipped_gantt_byte_for_byte` | full |
| LLR-101.3/1 | `folds.*.chosen`, `rows_by_fold_sel_s3_80` (the five fold levels, chosen in order) | `test_TC_6407_LLR_5728_1_fold_levels_chosen_in_order` | full |
| LLR-101.3/2 | `folds.<scope>.<size>`, `rows.<scope>.<size>` (20 frames: no group unfolding, hint or `+N not shown` row) | `test_TC_6410_LLR_5728_4_folds_rows_and_heights_for_five_scopes` | full |
| LLR-101.3/3 | `rows.all.194x29` (`▲n`/`✓n` on the project span row) | `test_TC_6488_LLR_5728_5_fold_marks` | full |
| LLR-101.3/4 | no-stage board vs the shipped `render_gantt` (folding unchanged without a staged project) | `test_TC_6384_LLR_5721_4_no_stage_board_is_the_shipped_gantt_byte_for_byte` | full |
| LLR-101.6/1 | `folds.*.chosen`, `rows_by_fold_sel_s3_80` (the five fold levels, chosen in order) | `test_TC_6407_LLR_5728_1_fold_levels_chosen_in_order` | full |
| LLR-101.6/2 | `folds.<scope>.<size>`, `rows.<scope>.<size>` (20 frames: no group unfolding, hint or `+N not shown` row) | `test_TC_6410_LLR_5728_4_folds_rows_and_heights_for_five_scopes` | full |
| LLR-101.6/3 | `rows.all.194x29` (`▲n`/`✓n` on the project span row) | `test_TC_6488_LLR_5728_5_fold_marks` | full |
| LLR-101.6/4 | no-stage board vs the shipped `render_gantt` (folding unchanged without a staged project) | `test_TC_6384_LLR_5721_4_no_stage_board_is_the_shipped_gantt_byte_for_byte` | full |
| LLR-207.1/1 | `folds.*.chosen`, `rows_by_fold_sel_s3_80` (the five fold levels, chosen in order) | `test_TC_6407_LLR_5728_1_fold_levels_chosen_in_order` | full |
| LLR-207.1/2 | `folds.<scope>.<size>`, `rows.<scope>.<size>` (20 frames: no group unfolding, hint or `+N not shown` row) | `test_TC_6410_LLR_5728_4_folds_rows_and_heights_for_five_scopes` | full |
| LLR-207.1/3 | `rows.all.194x29` (`▲n`/`✓n` on the project span row) | `test_TC_6488_LLR_5728_5_fold_marks` | full |
| LLR-207.1/4 | no-stage board vs the shipped `render_gantt` (folding unchanged without a staged project) | `test_TC_6384_LLR_5721_4_no_stage_board_is_the_shipped_gantt_byte_for_byte` | full |
| HLR-103/1 | `rows.project.196x62` (task and project rows' due chips `Jan 15`, `Dec 21`, `Jan 6`…) | `test_TC_6383_LLR_5721_3_project_stage_and_task_rows` | partial (the shipped chip's text is asserted; its tone is not) |
| HLR-103/2 | `stage_info.*` (the stage row's own chip: `✓` `done`, `<md end>` `over`/`mut`) | `test_TC_6385_LLR_5722_1_stage_glyph_chip_and_name_tones` | full |
| LLR-101.4/1 | `rows.project.196x62` (task and project rows' due chips `Jan 15`, `Dec 21`, `Jan 6`…) | `test_TC_6383_LLR_5721_3_project_stage_and_task_rows` | partial (the shipped chip's text is asserted; its tone is not) |
| LLR-101.4/2 | `stage_info.*` (the stage row's own chip: `✓` `done`, `<md end>` `over`/`mut`) | `test_TC_6385_LLR_5722_1_stage_glyph_chip_and_name_tones` | full |
| HLR-104/1 | `stage_rows.project.196x62`, `selection.walk_project_196x62_first4` (arrow order = the row map, no project row) | `test_TC_6411_LLR_5729_1_row_map_walk_clamp_and_reverse` | full |
| HLR-104/2 | `selection.heal` (a hidden selection heals to its stage row, else the first drawn stage row) | `test_TC_6411_LLR_5729_1_heal_after_a_fold_or_a_closed_roadblock` | full |
| HLR-104/3 | no-stage board: `↓`/`↑` over the shipped `nav_model` order | `test_TC_6481_LLR_5721_6_shipped_keys_off_the_stage_mode` | full |
| LLR-101.9/1 | `stage_rows.project.196x62`, `selection.walk_project_196x62_first4` (arrow order = the row map, no project row) | `test_TC_6411_LLR_5729_1_row_map_walk_clamp_and_reverse` | full |
| LLR-101.9/2 | `selection.heal` (a hidden selection heals to its stage row, else the first drawn stage row) | `test_TC_6411_LLR_5729_1_heal_after_a_fold_or_a_closed_roadblock` | full |
| LLR-101.9/3 | no-stage board: `↓`/`↑` over the shipped `nav_model` order | `test_TC_6481_LLR_5721_6_shipped_keys_off_the_stage_mode` | full |
| LLR-101.6/5 | `stage_rows.project.196x62`, `selection.walk_project_196x62_first4` (arrow order = the row map, no project row) | `test_TC_6411_LLR_5729_1_row_map_walk_clamp_and_reverse` | full |
| LLR-101.6/6 | `selection.heal` (a hidden selection heals to its stage row, else the first drawn stage row) | `test_TC_6411_LLR_5729_1_heal_after_a_fold_or_a_closed_roadblock` | full |
| LLR-101.6/7 | no-stage board: `↓`/`↑` over the shipped `nav_model` order | `test_TC_6481_LLR_5721_6_shipped_keys_off_the_stage_mode` | full |
| HLR-105/1 | `columns.<w>`, `axes.*` (shipped `gantt_columns` widths; the field equals the shipped `gantt_month_row`/`gantt_day_row` cadence and rules) | `test_TC_6382_LLR_5721_2_axis_fitted_to_stages_entries_goals_and_today` | full |
| HLR-105/2 | `ruler_project_196` (`today <wmd>` month label, blank day label), `axes.project.*.goal_cells` `◆` in the project hue | `test_TC_6480_LLR_5721_5_ruler_and_goal_marks` | partial (the label's text is asserted; its `accent` tone is not) |
| LLR-101.10/1 | `columns.<w>`, `axes.*` (shipped `gantt_columns` widths; the field equals the shipped `gantt_month_row`/`gantt_day_row` cadence and rules) | `test_TC_6382_LLR_5721_2_axis_fitted_to_stages_entries_goals_and_today` | full |
| LLR-101.10/2 | `ruler_project_196` (`today <wmd>` month label, blank day label), `axes.project.*.goal_cells` `◆` in the project hue | `test_TC_6480_LLR_5721_5_ruler_and_goal_marks` | partial (the label's text is asserted; its `accent` tone is not) |
| HLR-107/1 | `ruler_project_196` with `stage_move.back_from_s3.task` selected (no `⟦━⟧` echo, no project label) | `test_HLR_107_LLR_102_4_a_selected_task_leaves_the_ruler_unechoed` | full |
| HLR-107/2 | `stage_rows.project.196x62` (the selection is the reverse-video row) | `test_TC_6411_LLR_5729_1_row_map_walk_clamp_and_reverse` | full |
| LLR-102.4/1 | `ruler_project_196` with `stage_move.back_from_s3.task` selected (no `⟦━⟧` echo, no project label) | `test_HLR_107_LLR_102_4_a_selected_task_leaves_the_ruler_unechoed` | full |
| LLR-102.4/2 | `stage_rows.project.196x62` (the selection is the reverse-video row) | `test_TC_6411_LLR_5729_1_row_map_walk_clamp_and_reverse` | full |
| HLR-108/1 | `ahead.project.196x62` (AHEAD dates in `accent`) | `test_TC_6396_LLR_5725_1_ahead_events_and_order` | full |
| HLR-108/2 | `threads.project.196x62.sel_none[5]` (THREAD `+ ` in `accent`) | `test_TC_6400_LLR_5726_3_stakeholder_lines` | full |
| HLR-209/1 | `axes.project.118` (k 1) with a board calendar `MX` + one added Monday (Sat/Sun shaded, holiday weekdays not) | `test_HLR_209_LLR_209_1_weekend_ground_is_saturday_and_sunday_only` | full |
| LLR-209.1/1 | `axes.project.118` (k 1) with a board calendar `MX` + one added Monday (Sat/Sun shaded, holiday weekdays not) | `test_HLR_209_LLR_209_1_weekend_ground_is_saturday_and_sunday_only` | full |
| HLR-602/1 | `rows.project.196x62` (`◆ Go-live` drawn as a stage task row with its chip; no milestone lane row) | `test_TC_6383_LLR_5721_3_project_stage_and_task_rows` | full |
| LLR-602.1/1 | `rows.project.196x62` (`◆ Go-live` drawn as a stage task row with its chip; no milestone lane row) | `test_TC_6383_LLR_5721_3_project_stage_and_task_rows` | full |
| HLR-4601/1 | `rows.project.196x62` (`◆ Go-live` drawn as a stage task row with its chip; no milestone lane row) | `test_TC_6383_LLR_5721_3_project_stage_and_task_rows` | full |
| HLR-006/1 | `search.project.rows`, `search.board.*`, `search.no_match`, `search.project.frame_height`/`hits`/`total` | `test_TC_6406_LLR_5727_6_search_filters_only_task_rows` | full |
| LLR-006.1/1 | `search.project.rows`, `search.board.*`, `search.no_match`, `search.project.frame_height`/`hits`/`total` | `test_TC_6406_LLR_5727_6_search_filters_only_task_rows` | full |
| HLR-008/1 | `scopes.board.active`, `scopes.lens_acme.active` (`F` cycles the staged projects then off) | `test_TC_6402_LLR_5727_2_F_cycles_the_staged_projects_then_off` | full |
| HLR-008/2 | no-stage board: `F` cycles `visible_projects` then off as shipped | `test_TC_6481_LLR_5721_6_shipped_keys_off_the_stage_mode` | full |
| HLR-008/3 | the kanban's shipped `F` cycle reaches the stage-less App móvil | `test_TC_6415_LLR_5721_4_fallback_guards_focus_and_next_refresh` | full |
| LLR-008.1/1 | `scopes.board.active`, `scopes.lens_acme.active` (`F` cycles the staged projects then off) | `test_TC_6402_LLR_5727_2_F_cycles_the_staged_projects_then_off` | full |
| LLR-008.1/2 | no-stage board: `F` cycles `visible_projects` then off as shipped | `test_TC_6481_LLR_5721_6_shipped_keys_off_the_stage_mode` | full |
| LLR-008.1/3 | the kanban's shipped `F` cycle reaches the stage-less App móvil | `test_TC_6415_LLR_5721_4_fallback_guards_focus_and_next_refresh` | full |
| HLR-5628/1 | `scopes.lens_acme`, `rows.lens_acme.194x29` (`▌` origin marks) | `test_TC_6401_LLR_5727_1_scope_from_the_view_state` | full |
| HLR-5628/2 | `#` from the stage gantt, `scopes.lens_acme.active_names` | `test_TC_6484_LLR_5727_7_number_sign_opens_the_tag_picker` | full |
| HLR-5628/3 | `headers.lens_acme.chip`, `headers.all.chip` | `test_TC_6381_LLR_5721_1_head_title_right_and_lens_chip` | full |
| HLR-5628/4 | a lens with no staged project (`infra`) leaves the stage mode | `test_TC_6411_LLR_5729_1_lens_ids_and_lens_hooks` | partial (`stage_sel` None is asserted; the shipped frame's bytes are not) |
| LLR-5628.3/1 | `scopes.lens_acme`, `rows.lens_acme.194x29` (`▌` origin marks) | `test_TC_6401_LLR_5727_1_scope_from_the_view_state` | full |
| LLR-5628.3/2 | `#` from the stage gantt, `scopes.lens_acme.active_names` | `test_TC_6484_LLR_5727_7_number_sign_opens_the_tag_picker` | full |
| LLR-5628.3/3 | `headers.lens_acme.chip`, `headers.all.chip` | `test_TC_6381_LLR_5721_1_head_title_right_and_lens_chip` | full |
| LLR-5628.3/4 | a lens with no staged project (`infra`) leaves the stage mode | `test_TC_6411_LLR_5729_1_lens_ids_and_lens_hooks` | partial (`stage_sel` None is asserted; the shipped frame's bytes are not) |
| HLR-5624.5/1 | `a` on a stage, task and roadblock row of `# acme`; `b` on stage/roadblock rows; `stage_move.foreign` | `test_HLR_5624_5_LLR_5624_5_lens_refusals_on_every_stage_gantt_row` | full |
| HLR-5624.5/2 | `stage_move.foreign` (`<`/`>` on another board's row) | `test_TC_6420_LLR_5729_5_stage_moves_and_refusals` | full |
| LLR-5624.5/1 | `a` on a stage, task and roadblock row of `# acme`; `b` on stage/roadblock rows; `stage_move.foreign` | `test_HLR_5624_5_LLR_5624_5_lens_refusals_on_every_stage_gantt_row` | full |
| LLR-5624.5/2 | `stage_move.foreign` (`<`/`>` on another board's row) | `test_TC_6420_LLR_5729_5_stage_moves_and_refusals` | full |
| LLR-5016.3/1 | `legend_raw` vs `views.legend_entries("gantt")` with and without stages | `test_LLR_5016_3_the_help_legend_stays_the_shipped_gantt_legend` | full |
| LLR-5016.3/2 | `legend.196`, `legend_raw`, `legend.118`, `legend.80` (the pinned legend) | `test_TC_6408_LLR_5728_2_section_order_gaps_and_pinned_legend` | full |
