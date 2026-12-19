# E4 mutant battery, batch 2026-12-18-batch-02, increments R3a and R3b

Tree: worktree `mut-r3` (branch e4/mut-r3 = feat/ux-a-batch9-postmortem 98a76d0, GREEN). Runner `e4_mutants_r3.py` (adapted from the dev-flow template and `e4_mutants_b9.py`); raw results `e4-mutants-r3.json`; first pass `e4-mutants-r3.firstpass.json`; GREEN control `e4-mutants-r3-green.txt` (the four test files: 411 passed, 21 skipped, 0 failed; the 21 skips are the playwright/browser nodes).

Method: every anchor validated against the pristine files first (0 missing); each mutant is one minimal edit on a scratch copy of the tree, run against only its TC's nodes (`-k tc_<n>` over the files naming it, `-x`, a 420 s timeout; no timeout occurred), 12 parallel copies, the 4 timing mutants run serially; scratch copies deleted at the end. 112 NC rows (R3a 85, R3b 27) = 97 own mutants + 15 HLR-level NC rows that name the very edit of an LLR-level NC (they copy that row's result, marked in the note).

**Result over the 112 rows: 107 killed, 2 survived, 3 not applicable, 0 timeouts.** Over the 97 own mutants: 92 killed, 2 survived, 3 n-a.

## Findings

1. **SURVIVED, LLR-5973.6 (TC-7424)**: the field clamp `max(10, ...)` is never exercised at the two sizes the case table names. At 60x16 and 40x12 the narrow tier gives label 15 + chip 7 + gutters 3 = 25 columns, so the field is 14 cells at 40 columns (`frames.p-acme.40x12.cols.field` = 14) and `bw - 25 >= 10` holds down to W = 36; the clamp only acts under 36 columns. The NC's «at 40 columns the axis has 0 cells» is not true of the shipped tiers, so the tests cannot kill it. Needs a case at or under 35 columns (or the requirement's wording corrected).
2. **SURVIVED, LLR-5988.1 (TC-7488)**: the bound is too loose for the NC. With the roadblock cap removed in the SVG (1,000 rows drawn) the extraction took 520.6 ms against 509.9 ms on GREEN, bound 1000 ms. The cap itself is killed by TC-7477 and TC-7478-family nodes; this only says the timing node does not guard it.
3. **NOT-APPLICABLE, LLR-5987.1, .2, .3 (TC-7483, TC-7484, TC-7485)**: every node that names them is a playwright/browser node (3, 5 and 11 nodes, all skipped here: no playwright). The mutants are JS edits in `report_workspace.py`; they run on the browser CI.
4. First-pass note: LLR-5970.8 first SURVIVED because my mutant tested `status == "open"` while an open project's status is `on_track`; the mutant was corrected (`not in (completed, cancelled)`) and re-run: KILLED by TC-7407. Both lines are kept (first pass in the firstpass json).
5. Approximated NCs (the NC cannot be restored as written): LLR-5970.3 (first project of the board stands for `present_project_id`), LLR-5971.3 (the `is None` guard removed so `.id` of None raises), LLR-5971.1 (`pop_screen` before the push). All were killed.

Table (verdict is the first failing node, `-x`):

## R3a (the postmortem view)

| NC row | negative control | TC | verdict | killed by / note |
|---|---|---|---|---|
| LLR-5970.1 | resolve by the selected card only | 7400 | killed | test_tc_7400_r_opens_a_cancelled_project |
| HLR-5970 | resolve the project by the selected card only | 7400 | killed | test_tc_7400_r_opens_a_cancelled_project · same edit as R3a:LLR-5970.1 |
| LLR-5970.2 | open from the agenda too | 7401 | killed | test_tc_7401_r_refuses_in_view_2 |
| LLR-5970.3 | fall back to the first visible project | 7402 | killed | test_tc_7402_no_project_nothing_selected · the NC names `present_project_id`; approximated by the first project of the board |
| LLR-5970.4 | open it with empty sections | 7403 | killed | test_tc_7403_no_stages_refusal |
| LLR-5970.5 | skip the lens check | 7404 | killed | test_tc_7404_lens_refusal_open_board_row |
| LLR-5970.6 | pass None when the reader returns no record | 7405 | killed | test_tc_7405_unreadable_history_passes_an_empty_list |
| LLR-5970.7 | let the exception escape | 7406 | killed | test_tc_7406_a_raising_compilation_opens_nothing · `compile_postmortem` is patched to raise ValueError: the narrowed except lets it out |
| LLR-5970.8 | refuse an open project | 7407 | killed | test_tc_7407_opens_whatever_the_status |
| LLR-5971.1 | dismiss the list before pushing | 7408 | killed | test_tc_7408_r_on_the_list_pushes_over_it |
| HLR-5971 | no `r` binding on the list | 7408 | killed | test_tc_7408_r_on_the_list_pushes_over_it |
| LLR-5971.2 | close the list with the refusal | 7409 | killed | test_tc_7409_stageless_row_refuses_and_keeps_the_list |
| LLR-5971.3 | read the disabled row's id | 7410 | killed | test_tc_7410_empty_list_r_does_nothing · the empty list's `_current()` is None: `.id` of it raises AttributeError |
| LLR-5971.4 | keep the shipped one-row title with `r postmortem` added | 7411 | killed | test_tc_7411_two_title_rows_196x62 |
| LLR-5971.5 | mark every completed project | 7412 | killed | test_tc_7412_stageless_completed_has_no_chip |
| LLR-5972.1 | priority=True on the row | 7413 | killed | test_tc_7413_one_seat_row_after_p |
| LLR-5972.2 | drop `also` from the join | 7414 | killed | test_tc_7414_help_names_the_p_list |
| LLR-5972.3 | refuse it over the list with `refuse_screen` | 7415 | killed | test_tc_7415_palette_row_runs_the_lists_r |
| LLR-5972.4 | run it everywhere | 7416 | killed | test_tc_7416_palette_refuses_in_the_agenda |
| LLR-5972.5 | `views=None` | 7417 | killed | test_tc_7417_help_global_kanban_196x62 |
| HLR-5972 | declare the row with `views=None` | 7417 | killed | test_tc_7417_help_global_kanban_196x62 · same edit as R3a:LLR-5972.5 |
| LLR-5972.6 | no README row | 7418 | killed | test_tc_7418_readme_row · README edit: the law guard reads the Keys table |
| LLR-5973.1 | drop the day row | 7419 | killed | test_tc_7419_frame_rows_196x62 |
| HLR-5973 | one tier for every width | 7420 | killed | test_tc_7420_columns_p_acme_80x24 |
| LLR-5973.2 | start a span that does not fit at `lo` | 7420 | killed | test_tc_7420_a_two_year_span_ends_on_its_last_day |
| LLR-5973.3 | take every slip value | 7421 | killed | test_tc_7421_a_far_slip_value_leaves_the_span |
| LLR-5973.4 | mark `▼` on an open project | 7422 | killed | test_tc_7422_ruler_p_initech_196x62 |
| LLR-5973.5 | the E1 words of the key line | 7423 | killed | test_tc_7423_key_line_196x62 |
| LLR-5973.6 | the field as the width less the columns, unclamped | 7424 | survived | 2 passed, 305 deselected in 2.66s |
| LLR-5973.7 | the opened mark as `🚧` (2 cells) | 7425 | killed | test_tc_7425_painted_glyphs_are_in_the_table |
| LLR-5974.1 | percent against the actual days | 7426 | killed | test_tc_7426_head_closed_acme |
| LLR-5974.2 | the end day instead of TODAY | 7427 | killed | test_tc_7427_head_open_initech |
| HLR-5974 | write «completed» for every project | 7427 | killed | test_tc_7427_head_open_initech |
| LLR-5974.3 | drop the right part first | 7428 | killed | test_tc_7428_head_80x24 |
| LLR-5974.4 | the E1 painter (no not-started rule) | 7429 | killed | test_tc_7429_not_started_start_kept_196x62 |
| LLR-5974.5 | read the first stage only | 7430 | killed | test_tc_7430_legend_mixed |
| LLR-5974.6 | always the full key with `▼ closed` | 7431 | killed | test_tc_7431_legend_key_basis_today |
| LLR-5974.7 | ignore `end_basis` | 7491 | killed | test_tc_7491_head_last_activity |
| LLR-5975.1 | draw the open project's end as `┤` | 7432 | killed | test_tc_7432_project_row_p_initech_196x62 |
| LLR-5975.2 | ignore `so_far` | 7433 | killed | test_tc_7433_active_stage_chip |
| LLR-5975.3 | paint the whole actual in the hue (ignore `size_end`) | 7434 | killed | test_tc_7434_stage_cells_past_size |
| HLR-5975 | paint the whole actual in the hue | 7434 | killed | test_tc_7434_stage_cells_past_size · same edit as R3a:LLR-5975.3 |
| LLR-5975.4 | count every slip on its first stage | 7435 | killed | test_tc_7435_stage_right_1 |
| LLR-5976.1 | omit the still-open piece | 7436 | killed | test_tc_7436_roadblocks_rule_196x62 |
| LLR-5976.2 | print the owner's handle bare | 7437 | killed | test_tc_7437_roadblock_row_8 |
| LLR-5976.3 | paint the follow-ups before the spans | 7438 | killed | test_tc_7438_followup_drawn_over_a_span |
| HLR-5976 | draw no silent span | 7438 | killed | test_tc_7438_roadblock_cells |
| LLR-5976.4 | draw the owner bar on the day lattice | 7439 | killed | test_tc_7439_owner_rows_196x62 |
| LLR-5976.5 | draw nothing under BY OWNER | 7440 | killed | test_tc_7440_no_owner_line |
| LLR-5977.1 | always `weeks` | 7441 | killed | test_tc_7441_entries_rule_one_week |
| LLR-5977.2 | scale each kind on its own tallest week | 7442 | killed | test_tc_7442_one_scale_for_every_kind |
| HLR-5977 | scale each kind on its own tallest week | 7442 | killed | test_tc_7442_one_scale_for_every_kind · same edit as R3a:LLR-5977.2 |
| LLR-5978.1 | omit the cut day | 7443 | killed | test_tc_7443_added_rule_acme |
| HLR-5978 | omit the cut day from the tail | 7443 | killed | test_tc_7443_added_rule_acme · same edit as R3a:LLR-5978.1 |
| LLR-5978.2 | paint `+` in the accent | 7444 | killed | test_tc_7444_added_row_1 |
| LLR-5978.3 | draw nothing when no task was added | 7445 | killed | test_tc_7445_no_task_added_after_the_start |
| LLR-5979.1 | count the rows as the dates | 7446 | killed | test_tc_7446_slips_rule_acme |
| LLR-5979.2 | draw only the first and last values | 7447 | killed | test_tc_7447_slip_cells_and_right |
| HLR-5979 | draw only the first and last values | 7447 | killed | test_tc_7447_slip_cells_and_right · same edit as R3a:LLR-5979.2 |
| LLR-5980.1 | no key | 7448 | killed | test_tc_7448_phases_rule |
| LLR-5980.2 | scale on the first phase's p90 | 7449 | killed | test_tc_7449_phase_rows_acme |
| LLR-5980.3 | label the lead row `Next → Done` | 7450 | killed | test_tc_7450_lead_row_names_the_boards_phases |
| HLR-5980 | label the lead row `Next → Done` | 7450 | killed | test_tc_7450_lead_row_names_the_boards_phases · same edit as R3a:LLR-5980.3 |
| LLR-5981.1 | drop the notes | 7451 | killed | test_tc_7451_stages_note_first |
| LLR-5981.2 | paint every row | 7452 | killed | test_tc_7452_roadblocks_cut_at_50 |
| HLR-5981 | paint every roadblock | 7452 | killed | test_tc_7452_roadblocks_cut_at_50 · same edit as R3a:LLR-5981.2 |
| LLR-5981.3 | sum the reader's and R2's counts into one | 7453 | killed | test_tc_7453_foot_names_each_count |
| LLR-5981.4 | feed the name to Static.update as markup | 7454 | killed | test_tc_7454_hostile_literal_markup |
| LLR-5981.5 | no cut | 7455 | killed | test_tc_7455_head_name_cut |
| LLR-5982.1 | `esc` also leaves the focus | 7456 | killed | test_tc_7456_esc_back_to_the_kanban |
| LLR-5982.2 | six stops with BY OWNER skipped | 7457 | killed | test_tc_7457_tab_reaches_added |
| LLR-5982.3 | scroll a whole page | 7458 | killed | test_tc_7458_pgdn |
| LLR-5982.4 | one scroll for the whole screen | 7459 | killed | test_tc_7459_wheel_scrolls_the_body_only |
| LLR-5982.5 | write the deck too | 7490 | killed | test_tc_7490_h_writes_the_project_report |
| LLR-5982.6 | leave `o` unbound | 7461 | killed | test_tc_7461_o_opens_the_report |
| LLR-5982.7 | set the offer anyway | 7462 | killed | test_tc_7462_write_failure_notice_no_offer |
| LLR-5982.8 | leave the postmortem out of `check_action`'s early clause | 7463 | killed | test_tc_7463_every_held_seat_key_does_nothing[layer_toggle] |
| HLR-5982 | leave the seat open under the postmortem | 7463 | killed | test_tc_7463_every_held_seat_key_does_nothing[layer_toggle] · same edit as R3a:LLR-5982.8 |
| LLR-5982.9 | a window without the `o` row | 7492 | killed | test_tc_7492_question_mark_shows_the_keys_196x62 |
| LLR-5983.1 | paint every roadblock row | 7464 | killed | test_tc_7464_open_within_bound · timing test: run serially so the machine load does not decide it |
| LLR-5983.2 | compile on every repaint | 7465 | killed | test_tc_7465_resize_repaint_within_bound |
| HLR-5983 | compile on every repaint | 7465 | killed | test_tc_7465_resize_repaint_within_bound · same edit as R3a:LLR-5983.2 |
| LLR-5983.3 | leave the postmortem out of `_tick`'s date loop | 7466 | killed | test_tc_7466_date_change_compiles_again |
| LLR-5983.4 | an accent run on an ADDED row | 7467 | killed | test_tc_7467_accent_only_today_p_acme_196x62 |
| LLR-5983.5 | `┅` in the hue | 7468 | killed | test_tc_7468_tone_past |

## R3b (the H section)

| NC row | negative control | TC | verdict | killed by / note |
|---|---|---|---|---|
| LLR-5984.1 | emit the key only with a part | 7469 | killed | test_tc_7469_key_always_present |
| HLR-5984 | emit the key only when there is a part | 7469 | killed | test_tc_7469_key_always_present · same edit as R3b:LLR-5984.1 |
| LLR-5984.2 | compile for a closed project's heading against today (the open form) | 7470 | killed | test_tc_7470_project_part_acme |
| LLR-5984.3 | an empty section for a project with no stage | 7471 | killed | test_tc_7471_stageless_project_none |
| LLR-5984.4 | skip the archived ones | 7472 | killed | test_tc_7472_archived_closed_project_has_a_row |
| LLR-5984.5 | read per project | 7473 | killed | test_tc_7473_one_read_per_board |
| LLR-5984.6 | guard the compile only | 7474 | killed | test_tc_7474_raising_row_builder |
| LLR-5984.7 | read the histories before looking at the flag | 7493 | killed | test_tc_7493_no_part_no_read_all |
| LLR-5985.1 | ignore the end basis | 7475 | killed | test_tc_7475_heading_last_activity |
| LLR-5985.2 | format R2's values with f-strings (no not-started tile) | 7476 | killed | test_tc_7476_not_started_tile_holds_no_none |
| LLR-5985.3 | every roadblock in the SVG | 7477 | killed | test_tc_7477_chart_cut_at_50 |
| LLR-5985.4 | cap the tables at 50 | 7478 | killed | test_tc_7478_tables_hold_every_row |
| LLR-5985.5 | drop the notes | 7479 | killed | test_tc_7479_missing_note_app |
| LLR-5985.6 | a stage name unescaped | 7480 | killed | test_tc_7480_constant_tags |
| HLR-5985 | insert a stage name unescaped | 7480 | killed | test_tc_7480_constant_tags · same edit as R3b:LLR-5985.6 |
| LLR-5986.1 | the delta from the stage rows' sum | 7481 | killed | test_tc_7481_closed_row_0 |
| HLR-5986 | take the delta from the stage rows' sum | 7481 | killed | test_tc_7481_closed_row_0 · same edit as R3b:LLR-5986.1 |
| LLR-5986.2 | project order | 7482 | killed | test_tc_7482_order_newest_first |
| LLR-5987.1 | a chip with no part | 7483 | not-applicable | every node skipped: 3 skipped, 20 deselected in 1.09s · JS edit; killer nodes are browser nodes |
| LLR-5987.2 | keep the rows of the projects that have a kept task | 7484 | not-applicable | every node skipped: 5 skipped, 18 deselected in 1.04s · JS edit; killer nodes are browser nodes |
| LLR-5987.3 | reduce the part by project only | 7485 | not-applicable | every node skipped: 11 skipped, 12 deselected in 0.91s · JS edit; killer nodes are browser nodes |
| LLR-5987.4 | render the section into SHELL | 7486 | killed | test_tc_7486_shell_holds_no_board_text_project |
| HLR-5987 | build the section into the shell | 7486 | killed | test_tc_7486_shell_holds_no_board_text_project · same edit as R3b:LLR-5987.4 |
| LLR-5987.5 | the deck lists the part's HTML | 7487 | killed | test_tc_7487_deck_ignores_the_part |
| LLR-5988.1 | the SVG with every roadblock | 7488 | survived | 1 passed, 60 deselected in 4.43s · timing test: run serially |
| LLR-5988.2 | read the history per project | 7489 | killed | test_tc_7489_closed_extract_within_bound · timing test: run serially |
| HLR-5988 | read the history per project | 7489 | killed | test_tc_7489_closed_extract_within_bound · same edit as R3b:LLR-5988.2 |
