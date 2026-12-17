# Test cases — incT4, group T4 (the lens drawn and presented)

Requirements: `.dev-flow/2026-12-17-batch-01/incT4/01-requirements.md`.
Rulings: `.dev-flow/2026-12-17-batch-01/00-e1-rulings.md`, `00-e3-rulings.md`,
`incT4/e1-corrections.md`, `incT4/e3-corrections.md` (its `## Addenda for E4`
are reflected in the extra thresholds and negative controls).
Id patterns for trace_check: `US-5604`, `HLR-563*`, `LLR-563*`, `AT-563*`,
`TC-60[3-6]*`.

Every expected value is read from
`.dev-flow/2026-12-17-batch-01/incT4/examples/examples.json`; nothing is
retyped or hand-counted. `full` = the product itself (`views` / `app` /
`lens.compose` / the written deck bytes / the real keys) produces what is
asserted.

## Case table

| requirement / alternative | example id | test name | full or partial |
|---|---|---|---|
| US-5604/1 | AT-5634, AT-5635 | test_AT_5634_the_lens_chip_in_the_head_row_and_key_line; test_AT_5635_r_presents_the_lens | full |
| US-5604/2 | AT-5636 | test_AT_5636_x_exports_the_lens_deck | full |
| HLR-5631/1 | kanban[196].bands, band_chip_styles | test_TC_6031_band_chip_fact_and_styles; test_TC_6033_band_rule_widths_at_all_four_widths; test_AT_5631_the_kanban_band_of_a_lens | full |
| HLR-5631/2 | kanban_modes.matrix[196].rows, kanban_modes.lanes[196].rows | test_TC_6064_kanban_matrix_marks_every_project_row; test_TC_6065_kanban_lanes_project_labels_carry_board_mark; test_AT_5631_the_kanban_band_of_a_lens | full |
| HLR-5631/3 | kanban_modes.priority, kanban_modes.horizon | test_TC_6066_priority_and_horizon_cards_carry_board_marks; test_AT_5631_the_kanban_band_of_a_lens | full |
| HLR-5631/4 | kanban[196].high_band | test_TC_6035_high_band_keeps_no_board_chip; test_AT_5631_the_kanban_band_of_a_lens | full |
| HLR-5632/1 | gantt[196].labels, gantt[196].marker_hex | test_TC_6036_gantt_mark_labels_and_colours; test_TC_6037_gantt_label_runs_in_one_fewer_cell_and_sheds; test_AT_5632_the_gantts_board_marks | full |
| HLR-5633/1 | present_labels[196].labels, present_label_shed | test_TC_6038_present_view3_labels_and_marker_colours; test_TC_6039_present_label_shed_and_long_labels; test_AT_5633_the_present_view3_board_marks | full |
| HLR-5634/1 | head.acme, head.every, present_hint | test_TC_6040_lens_chip_markup_text_and_label_tuple; test_TC_6041_lens_chip_in_kanban_and_gantt_heads_and_fallback; test_TC_6042_present_key_line_opens_with_lens_chip; test_AT_5634_the_lens_chip_in_the_head_row_and_key_line | full |
| HLR-5634/2 | present_frame_no_chip | test_TC_6062_lens_chip_never_reaches_the_frame_or_export; test_AT_5634_the_lens_chip_in_the_head_row_and_key_line | full |
| HLR-5635/1 | present_headers.gantt, present_headers.all | test_TC_6043_r_opens_lens_view1_and_view3_headers; test_TC_6044_view12_project_ids_foreign_header_and_no_mark; test_TC_6045_view3_presents_every_shown_project; test_AT_5635_r_presents_the_lens | full |
| HLR-5635/2 | empty_present.present_project_id | test_TC_6046_empty_lens_refuses_with_the_exact_notice; test_AT_5635_r_presents_the_lens | full |
| HLR-5635/3 | presentation curation refusal message | test_TC_6067_presentation_curation_refuses_in_a_lens | full |
| LLR-5635.5/1 | presentation curation refusal message | test_TC_6067_presentation_curation_refuses_in_a_lens | full |
| HLR-5636/1 | deck.lanes, deck.slides, present_headers.file_view3 | test_TC_6047_deck_lanes_order_names_and_reports_folder; test_TC_6048_deck_slide_sub_lines_name_their_board; test_TC_6049_deck_overview_and_cover_group_by_origin_board; test_AT_5636_x_exports_the_lens_deck | full |
| HLR-5636/2 | deck.view1_lanes, deck.excluded_projects_absent | test_TC_6050_deck_view12_holds_only_presented_project_and_lane; test_TC_6051_deck_holds_only_the_lens_projects; test_AT_5636_x_exports_the_lens_deck | full |
| HLR-5636/3 | hostile.deck_raw_script, hostile.deck_escaped_board | test_TC_6052_deck_escapes_hostile_board_and_project; test_AT_5636_x_exports_the_lens_deck | full |
| HLR-5637/1 | origin_probe | test_TC_6053_origin_probe_and_views_calls_origin_at_every_seat; test_AT_5637_no_lens_goldens_and_origin_probe | full |
| HLR-5637/2 | goldens | test_TC_6054_no_lens_goldens_unchanged; test_AT_5637_no_lens_goldens_and_origin_probe | full |
| HLR-5638/1 | hostile, whitespace_board_name, board_chip_cut | test_TC_6055_hostile_board_project_and_tag_paint_literally; test_TC_6056_board_chip_cut_measures_in_cells; test_TC_6057_load_rule_strips_controls_and_whitespace_flattens; test_AT_5638_hostile_and_wide_text | full |
| HLR-5638/2 | unknown_colour_band, board_hex_unknown_fallback | test_TC_6058_unknown_and_hostile_colours_draw_violet; test_AT_5638_hostile_and_wide_text | full |
| HLR-5639/1 | keys.present, keys.present_views, keys.export | test_TC_6059_r_key_seat_windows_path_and_palette_fallback; test_TC_6060_presentation_view_keys_and_tab_bindings; test_TC_6061_export_is_bound_to_x_alone; test_AT_5639_key_delivery_and_marks_head | full |
| HLR-5639/2 | marks_head | test_TC_6063_marks_manager_head_names_percent; test_AT_5639_key_delivery_and_marks_head | full |
| LLR-5631.1/1 | kanban[196].bands | test_TC_6031_band_chip_fact_and_styles | full |
| LLR-5631.1/2 | band_chip_styles | test_TC_6031_band_chip_fact_and_styles | full |
| LLR-5631.2/1 | board_chip_cut[0..3] | test_TC_6032_board_name_cut_to_14_cells; test_TC_6056_board_chip_cut_measures_in_cells | full |
| LLR-5631.3/1 | kanban[196..80].bands | test_TC_6033_band_rule_widths_at_all_four_widths | full |
| LLR-5631.3/2 | kanban[196..80].band_plain_lengths | test_TC_6033_band_rule_widths_at_all_four_widths; test_AT_5631_the_kanban_band_of_a_lens | full |
| LLR-5631.4/1 | kanban_long[196..80] | test_TC_6034_long_band_keeps_chip_and_drops_facts_first; test_AT_5631_the_kanban_band_of_a_lens | full |
| LLR-5631.5/1 | kanban[196..80].high_band | test_TC_6035_high_band_keeps_no_board_chip | full |
| LLR-5631.6/1 | kanban_modes.matrix[196..80].rows | test_TC_6064_kanban_matrix_marks_every_project_row; test_AT_5631_the_kanban_band_of_a_lens | full |
| LLR-5631.6/2 | kanban_modes.matrix[196..80].marker_hex | test_TC_6064_kanban_matrix_marks_every_project_row | full |
| LLR-5631.7/1 | kanban_modes.lanes[196..80].rows | test_TC_6065_kanban_lanes_project_labels_carry_board_mark; test_AT_5631_the_kanban_band_of_a_lens | full |
| LLR-5631.7/2 | kanban_modes.lanes[196..80].marker_hex | test_TC_6065_kanban_lanes_project_labels_carry_board_mark | full |
| LLR-5631.8/1 | kanban_modes.priority.<w>.marked_cards | test_TC_6066_priority_and_horizon_cards_carry_board_marks; test_AT_5631_the_kanban_band_of_a_lens | full |
| LLR-5631.8/2 | kanban_modes.horizon.<w>.marked_cards | test_TC_6066_priority_and_horizon_cards_carry_board_marks; test_AT_5631_the_kanban_band_of_a_lens | full |
| LLR-5631.8/3 | kanban_modes.priority[196].sample, kanban_modes.horizon[196].sample | test_TC_6066_priority_and_horizon_cards_carry_board_marks; test_AT_5631_the_kanban_band_of_a_lens | full |
| LLR-5631.8/4 | gantt[196].marker_hex | test_TC_6066_priority_and_horizon_cards_carry_board_marks | full |
| LLR-5632.1/1 | gantt[196..80].labels | test_TC_6036_gantt_mark_labels_and_colours; test_AT_5632_the_gantts_board_marks | full |
| LLR-5632.1/2 | gantt[196].marker_hex | test_TC_6036_gantt_mark_labels_and_colours; test_AT_5632_the_gantts_board_marks | full |
| LLR-5632.2/1 | gantt_long[196..80].label | test_TC_6037_gantt_label_runs_in_one_fewer_cell_and_sheds; test_AT_5632_the_gantts_board_marks | full |
| LLR-5632.2/2 | gantt[80].labels | test_TC_6037_gantt_label_runs_in_one_fewer_cell_and_sheds | full |
| LLR-5633.1/1 | present_labels[196..80].labels | test_TC_6038_present_view3_labels_and_marker_colours; test_AT_5633_the_present_view3_board_marks | full |
| LLR-5633.1/2 | gantt[196].marker_hex | test_TC_6038_present_view3_labels_and_marker_colours; test_AT_5633_the_present_view3_board_marks | full |
| LLR-5633.2/1 | present_label_shed.with_marker, present_label_shed.no_marker | test_TC_6039_present_label_shed_and_long_labels; test_AT_5633_the_present_view3_board_marks | full |
| LLR-5633.2/2 | present_labels.long-118.label, present_labels.long-80.label | test_TC_6039_present_label_shed_and_long_labels | full |
| LLR-5634.1/1 | head.acme.board_chip_markup, head.acme.board_chip_plain | test_TC_6040_lens_chip_markup_text_and_label_tuple; test_AT_5634_the_lens_chip_in_the_head_row_and_key_line | full |
| LLR-5634.1/2 | head.acme.chip_text_plain, head.acme.chip_text_cells | test_TC_6040_lens_chip_markup_text_and_label_tuple; test_AT_5634_the_lens_chip_in_the_head_row_and_key_line | full |
| LLR-5634.1/3 | lens_label_tuple, lens_counts | test_TC_6040_lens_chip_markup_text_and_label_tuple | full |
| LLR-5634.2/1 | head.acme.kanban_head_<w>, head.every.kanban_head_<w> | test_TC_6041_lens_chip_in_kanban_and_gantt_heads_and_fallback; test_AT_5634_the_lens_chip_in_the_head_row_and_key_line | full |
| LLR-5634.2/2 | head.acme.gantt_head_<w>, head.every.gantt_head_<w> | test_TC_6041_lens_chip_in_kanban_and_gantt_heads_and_fallback; test_AT_5634_the_lens_chip_in_the_head_row_and_key_line | full |
| LLR-5634.2/3 | head.fallback.plain | test_TC_6041_lens_chip_in_kanban_and_gantt_heads_and_fallback; test_AT_5634_the_lens_chip_in_the_head_row_and_key_line | full |
| LLR-5634.3/1 | present_hint.acme/every.<w> | test_TC_6042_present_key_line_opens_with_lens_chip; test_AT_5634_the_lens_chip_in_the_head_row_and_key_line | full |
| LLR-5634.3/2 | present_hint.acme/every.chip_cut_36 | test_TC_6042_present_key_line_opens_with_lens_chip | full |
| LLR-5634.4/1 | present_frame_no_chip | test_TC_6062_lens_chip_never_reaches_the_frame_or_export; test_AT_5634_the_lens_chip_in_the_head_row_and_key_line | full |
| LLR-5634.4/2 | present_labels[118/80].header | test_TC_6062_lens_chip_never_reaches_the_frame_or_export | full |
| LLR-5635.1/1 | present_headers.gantt | test_TC_6043_r_opens_lens_view1_and_view3_headers; test_AT_5635_r_presents_the_lens | full |
| LLR-5635.1/2 | present_headers.all | test_TC_6043_r_opens_lens_view1_and_view3_headers; test_AT_5635_r_presents_the_lens | full |
| LLR-5635.2/1 | present_headers.split | test_TC_6044_view12_project_ids_foreign_header_and_no_mark; test_AT_5635_r_presents_the_lens | full |
| LLR-5635.2/2 | present_headers.present_project_id, present_project_id_foreign | test_TC_6044_view12_project_ids_foreign_header_and_no_mark | full |
| LLR-5635.2/3 | present_headers.foreign_gantt | test_TC_6044_view12_project_ids_foreign_header_and_no_mark; test_AT_5635_r_presents_the_lens | full |
| LLR-5635.2/4 | views 1/2 no board mark | test_TC_6044_view12_project_ids_foreign_header_and_no_mark | full |
| LLR-5635.3/1 | present_headers.all, present_headers.projects_in_all | test_TC_6045_view3_presents_every_shown_project; test_AT_5635_r_presents_the_lens | full |
| LLR-5635.3/2 | present_labels[118].labels | test_TC_6045_view3_presents_every_shown_project; test_AT_5635_r_presents_the_lens | full |
| LLR-5635.4/1 | empty_present.present_project_id | test_TC_6046_empty_lens_refuses_with_the_exact_notice; test_AT_5635_r_presents_the_lens | full |
| LLR-5636.1/1 | present_headers.file_view12, present_headers.file_view3 | test_TC_6047_deck_lanes_order_names_and_reports_folder; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-5636.1/2 | deck.lanes, present_order(lens) | test_TC_6047_deck_lanes_order_names_and_reports_folder; test_TC_6047_lane_overview_order_follows_present_order_with_ranks; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-5636.1/3 | deck.reports_folder_relative, deck.reports_folder_is_open_board | test_TC_6047_deck_lanes_order_names_and_reports_folder; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-5636.1/4 | deck.reports_folder_beside_synthetic, deck.reports_folder_in_other_board | test_TC_6047_deck_lanes_order_names_and_reports_folder; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-5636.2/1 | deck.slides, deck.sha256_view3 | test_TC_6048_deck_slide_sub_lines_name_their_board; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-5636.3/1 | deck.overview_boards | test_TC_6049_deck_overview_and_cover_group_by_origin_board; test_TC_6047_lane_overview_order_follows_present_order_with_ranks; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-5636.3/2 | deck.cover_rows | test_TC_6049_deck_overview_and_cover_group_by_origin_board; test_TC_6047_lane_overview_order_follows_present_order_with_ranks; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-5636.4/1 | deck.view1_lanes | test_TC_6050_deck_view12_holds_only_presented_project_and_lane; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-5636.4/2 | deck.view1_slide_boards | test_TC_6050_deck_view12_holds_only_presented_project_and_lane; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-5636.4/3 | one project slide in views 1/2 | test_TC_6050_deck_view12_holds_only_presented_project_and_lane; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-5636.5/1 | deck.slides project names | test_TC_6051_deck_holds_only_the_lens_projects; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-5636.5/2 | deck.excluded_projects_absent | test_TC_6051_deck_holds_only_the_lens_projects; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-5636.6/1 | hostile.deck_raw_script | test_TC_6052_deck_escapes_hostile_board_and_project; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-5636.6/2 | hostile.deck_escaped_board, hostile.deck_escaped_project | test_TC_6052_deck_escapes_hostile_board_and_project; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-5637.1/1 | origin_probe | test_TC_6053_origin_probe_and_views_calls_origin_at_every_seat; test_AT_5637_no_lens_goldens_and_origin_probe | full |
| LLR-5637.1/2 | AST origin seat check | test_TC_6053_origin_probe_and_views_calls_origin_at_every_seat | full |
| LLR-5637.2/1 | goldens.band_base, goldens.band_app | test_TC_6054_no_lens_goldens_unchanged; test_AT_5637_no_lens_goldens_and_origin_probe | full |
| LLR-5637.2/2 | goldens.present | test_TC_6054_no_lens_goldens_unchanged; test_AT_5637_no_lens_goldens_and_origin_probe | full |
| LLR-5638.1/1 | hostile.band, hostile.gantt_label, hostile.head, hostile.chip_plain | test_TC_6055_hostile_board_project_and_tag_paint_literally; test_AT_5638_hostile_and_wide_text | full |
| LLR-5638.1/2 | whitespace_board_name.short/long | test_TC_6055_hostile_board_project_and_tag_paint_literally; test_TC_6057_load_rule_strips_controls_and_whitespace_flattens; test_AT_5638_hostile_and_wide_text | full |
| LLR-5638.2/1 | board_chip_cut | test_TC_6056_board_chip_cut_measures_in_cells; test_AT_5638_hostile_and_wide_text | full |
| LLR-5638.3/1 | control_example.raw/loaded/stripped_by_load | test_TC_6057_load_rule_strips_controls_and_whitespace_flattens; test_AT_5638_hostile_and_wide_text | full |
| LLR-5638.3/2 | control_example.registry_raw/registry_cleaned | test_TC_6057_load_rule_strips_controls_and_whitespace_flattens; test_AT_5638_hostile_and_wide_text | full |
| LLR-5638.3/3 | whitespace_board_name.flat/fitted | test_TC_6057_load_rule_strips_controls_and_whitespace_flattens; test_AT_5638_hostile_and_wide_text | full |
| LLR-5638.4/1 | board_hex_unknown, board_hex_unknown_fallback | test_TC_6058_unknown_and_hostile_colours_draw_violet | full |
| LLR-5638.4/2 | unknown_colour_band.<case>.tone, chip_style | test_TC_6058_unknown_and_hostile_colours_draw_violet | full |
| LLR-5638.4/3 | unknown_colour_band.<case>.band | test_TC_6058_unknown_and_hostile_colours_draw_violet; test_AT_5638_hostile_and_wide_text | full |
| LLR-5639.1/1 | keys.present | test_TC_6059_r_key_seat_windows_path_and_palette_fallback; test_AT_5639_key_delivery_and_marks_head | full |
| LLR-5639.1/2 | Windows R delivery | test_TC_6059_r_key_seat_windows_path_and_palette_fallback; test_AT_5639_key_delivery_and_marks_head | full |
| LLR-5639.1/3 | HelpModal -> palette Present | test_TC_6059_r_key_seat_windows_path_and_palette_fallback; test_AT_5639_key_delivery_and_marks_head | full |
| LLR-5639.2/1 | keys.present_views | test_TC_6060_presentation_view_keys_and_tab_bindings; test_AT_5639_key_delivery_and_marks_head | full |
| LLR-5639.2/2 | keys.present_bindings | test_TC_6060_presentation_view_keys_and_tab_bindings; test_AT_5639_key_delivery_and_marks_head | full |
| LLR-5639.3/1 | keys.export | test_TC_6061_export_is_bound_to_x_alone; test_AT_5636_x_exports_the_lens_deck; test_AT_5639_key_delivery_and_marks_head | full |
| LLR-5639.3/2 | keys.present_bindings (export row) | test_TC_6061_export_is_bound_to_x_alone | full |
| LLR-5639.4/1 | marks_head[196/118/80] | test_TC_6063_marks_manager_head_names_percent; test_AT_5639_key_delivery_and_marks_head | full |
| LLR-5639.4/2 | no `# Milestone classes` | test_TC_6063_marks_manager_head_names_percent; test_AT_5639_key_delivery_and_marks_head | full |
| AT-5631/1 | kanban[196..80].bands | test_AT_5631_the_kanban_band_of_a_lens | full |
| AT-5631/2 | kanban_long[80] | test_AT_5631_the_kanban_band_of_a_lens | full |
| AT-5631/3 | kanban_modes.matrix/lanes | test_AT_5631_the_kanban_band_of_a_lens | full |
| AT-5631/4 | kanban_modes.priority/horizon | test_AT_5631_the_kanban_band_of_a_lens | full |
| AT-5632/1 | gantt[196..80].labels | test_AT_5632_the_gantts_board_marks | full |
| AT-5632/2 | gantt[196].marker_hex | test_AT_5632_the_gantts_board_marks | full |
| AT-5632/3 | gantt_long[196..80] | test_AT_5632_the_gantts_board_marks | full |
| AT-5633/1 | present_labels[196..80].labels | test_AT_5633_the_present_view3_board_marks | full |
| AT-5633/2 | present_label_shed.with_marker | test_AT_5633_the_present_view3_board_marks | full |
| AT-5634/1 | head.acme/every.kanban_head_<w> | test_AT_5634_the_lens_chip_in_the_head_row_and_key_line | full |
| AT-5634/2 | head.acme/every.gantt_head_<w> | test_AT_5634_the_lens_chip_in_the_head_row_and_key_line | full |
| AT-5634/3 | head.fallback.plain | test_AT_5634_the_lens_chip_in_the_head_row_and_key_line | full |
| AT-5634/4 | present_hint.acme/every.<w> | test_AT_5634_the_lens_chip_in_the_head_row_and_key_line | full |
| AT-5634/5 | present_frame_no_chip | test_AT_5634_the_lens_chip_in_the_head_row_and_key_line | full |
| AT-5635/1 | present_headers.gantt | test_AT_5635_r_presents_the_lens | full |
| AT-5635/2 | present_headers.split, present_headers.all | test_AT_5635_r_presents_the_lens | full |
| AT-5635/3 | present_headers.foreign_gantt | test_AT_5635_r_presents_the_lens | full |
| AT-5635/4 | empty_present.present_project_id | test_AT_5635_r_presents_the_lens | full |
| AT-5635/5 | presentation curation refusal message | test_TC_6067_presentation_curation_refuses_in_a_lens | full |
| AT-5636/1 | deck.slides, deck.overview_boards, deck.cover_rows | test_AT_5636_x_exports_the_lens_deck | full |
| AT-5636/2 | present_headers.file_view3, deck.sha256_view3 | test_AT_5636_x_exports_the_lens_deck | full |
| AT-5636/3 | present_headers.file_view12, deck.view1_slide_boards | test_AT_5636_x_exports_the_lens_deck | full |
| AT-5636/4 | hostile.deck_* | test_AT_5636_x_exports_the_lens_deck | full |
| AT-5637/1 | goldens | test_AT_5637_no_lens_goldens_and_origin_probe | full |
| AT-5637/2 | origin_probe | test_AT_5637_no_lens_goldens_and_origin_probe | full |
| AT-5638/1 | hostile.band/gantt_label/head | test_AT_5638_hostile_and_wide_text | full |
| AT-5638/2 | board_chip_cut | test_AT_5638_hostile_and_wide_text | full |
| AT-5638/3 | control_example | test_AT_5638_hostile_and_wide_text | full |
| AT-5638/4 | whitespace_board_name | test_AT_5638_hostile_and_wide_text | full |
| AT-5638/5 | unknown_colour_band | test_AT_5638_hostile_and_wide_text | full |
| AT-5639/1 | keys.present, keys.present_views, keys.export | test_AT_5639_key_delivery_and_marks_head | full |
| AT-5639/2 | marks_head | test_AT_5639_key_delivery_and_marks_head | full |
| AT-5639/3 | palette fallback | test_AT_5639_key_delivery_and_marks_head | full |
| TC-6031/1 | kanban[196].bands, band_chip_styles | test_TC_6031_band_chip_fact_and_styles | full |
| TC-6032/1 | board_chip_cut | test_TC_6032_board_name_cut_to_14_cells | full |
| TC-6033/1 | kanban[196..80].bands, band_plain_lengths | test_TC_6033_band_rule_widths_at_all_four_widths | full |
| TC-6034/1 | kanban_long[196..80] | test_TC_6034_long_band_keeps_chip_and_drops_facts_first | full |
| TC-6035/1 | kanban[196..80].high_band | test_TC_6035_high_band_keeps_no_board_chip | full |
| TC-6036/1 | gantt[196..80].labels, marker_hex | test_TC_6036_gantt_mark_labels_and_colours | full |
| TC-6037/1 | gantt_long[196..80], gantt[80].labels | test_TC_6037_gantt_label_runs_in_one_fewer_cell_and_sheds | full |
| TC-6038/1 | present_labels[196..80].labels, marker_hex | test_TC_6038_present_view3_labels_and_marker_colours | full |
| TC-6039/1 | present_label_shed, present_labels.long-118/80 | test_TC_6039_present_label_shed_and_long_labels | full |
| TC-6040/1 | head.acme/every, lens_label_tuple, lens_counts | test_TC_6040_lens_chip_markup_text_and_label_tuple | full |
| TC-6041/1 | head.<key>.<kanban/gantt>_head_<w>, head.fallback | test_TC_6041_lens_chip_in_kanban_and_gantt_heads_and_fallback | full |
| TC-6042/1 | present_hint, chip_cut_36 | test_TC_6042_present_key_line_opens_with_lens_chip | full |
| TC-6043/1 | present_headers.gantt, present_headers.all | test_TC_6043_r_opens_lens_view1_and_view3_headers | full |
| TC-6044/1 | present_headers.split/foreign_gantt, present_project_id* | test_TC_6044_view12_project_ids_foreign_header_and_no_mark | full |
| TC-6045/1 | present_headers.all, present_headers.projects_in_all, present_labels[118] | test_TC_6045_view3_presents_every_shown_project | full |
| TC-6046/1 | empty_present.present_project_id | test_TC_6046_empty_lens_refuses_with_the_exact_notice | full |
| TC-6047/1 | deck.lanes, present_headers.file_*, deck.reports_folder_* | test_TC_6047_deck_lanes_order_names_and_reports_folder | full |
| TC-6048/1 | deck.slides, deck.sha256_view3 | test_TC_6048_deck_slide_sub_lines_name_their_board | full |
| TC-6049/1 | deck.overview_boards, deck.cover_rows | test_TC_6049_deck_overview_and_cover_group_by_origin_board | full |
| TC-6050/1 | deck.view1_lanes, deck.view1_slide_boards | test_TC_6050_deck_view12_holds_only_presented_project_and_lane | full |
| TC-6051/1 | deck.slides, deck.excluded_projects_absent | test_TC_6051_deck_holds_only_the_lens_projects | full |
| TC-6052/1 | hostile.deck_raw_script, deck_escaped_board, deck_escaped_project | test_TC_6052_deck_escapes_hostile_board_and_project | full |
| TC-6053/1 | origin_probe, AST origin seats | test_TC_6053_origin_probe_and_views_calls_origin_at_every_seat | full |
| TC-6054/1 | goldens | test_TC_6054_no_lens_goldens_unchanged | full |
| TC-6055/1 | hostile, whitespace_board_name | test_TC_6055_hostile_board_project_and_tag_paint_literally | full |
| TC-6056/1 | board_chip_cut | test_TC_6056_board_chip_cut_measures_in_cells | full |
| TC-6057/1 | control_example, whitespace_board_name | test_TC_6057_load_rule_strips_controls_and_whitespace_flattens | full |
| TC-6058/1 | unknown_colour_band, board_hex_unknown* | test_TC_6058_unknown_and_hostile_colours_draw_violet | full |
| TC-6059/1 | keys.present, Windows R, palette Present | test_TC_6059_r_key_seat_windows_path_and_palette_fallback | full |
| TC-6060/1 | keys.present_views, keys.present_bindings | test_TC_6060_presentation_view_keys_and_tab_bindings | full |
| TC-6061/1 | keys.export, keys.present_bindings | test_TC_6061_export_is_bound_to_x_alone | full |
| TC-6062/1 | present_frame_no_chip, present_labels headers | test_TC_6062_lens_chip_never_reaches_the_frame_or_export | full |
| TC-6063/1 | marks_head[196/118/80] | test_TC_6063_marks_manager_head_names_percent | full |
| TC-6064/1 | kanban_modes.matrix[196..80] | test_TC_6064_kanban_matrix_marks_every_project_row | full |
| TC-6065/1 | kanban_modes.lanes[196..80] | test_TC_6065_kanban_lanes_project_labels_carry_board_mark | full |
| TC-6066/1 | kanban_modes.priority/horizon | test_TC_6066_priority_and_horizon_cards_carry_board_marks | full |
| TC-6067/1 | presentation curation refusal message, views, deck.sha256_view3 | test_TC_6067_presentation_curation_refuses_in_a_lens | full |

## Amended canon requirements — rows for the amended clause

The canon requirements this increment amends (§8 of the requirements): the
clauses below stay covered by existing tests or by the incT4 tests that prove
the lens face; `tests/band_shed_*.json` and
`tests/milestone_row_present_base.json` are never re-baselined.

| requirement | example id | test name | full or partial |
|---|---|---|---|
| HLR-2203/1 | head.acme, head.every | test_TC_6040_lens_chip_markup_text_and_label_tuple; test_TC_6041_lens_chip_in_kanban_and_gantt_heads_and_fallback; test_TC_2203_board_chip | full |
| LLR-2203.1/1 | lens_label_tuple | test_TC_6040_lens_chip_markup_text_and_label_tuple | full |
| HLR-2402/1 | present_hint | test_TC_6042_present_key_line_opens_with_lens_chip | full |
| LLR-2402.1/1 | present_hint | test_TC_6042_present_key_line_opens_with_lens_chip | full |
| HLR-2408/1 | head.acme.board_chip_markup, head.acme.chip_text_plain | test_TC_6040_lens_chip_markup_text_and_label_tuple; test_LLR_2408_1_the_start_modals_show_the_lens_chip | full |
| LLR-2408.1/1 | head.acme.chip_text_plain | test_LLR_2408_1_the_start_modals_show_the_lens_chip; test_TC_2408_the_titles_open_with_the_chip | full |
| HLR-303/1 | kanban[196..80].bands | test_TC_6031_band_chip_fact_and_styles; test_TC_6033_band_rule_widths_at_all_four_widths | full |
| LLR-303.1/1 | kanban[196..80].bands | test_TC_6031_band_chip_fact_and_styles; test_TC_6033_band_rule_widths_at_all_four_widths | full |
| LLR-101.11/1 | gantt[196..80].labels | test_TC_6036_gantt_mark_labels_and_colours; test_TC_6037_gantt_label_runs_in_one_fewer_cell_and_sheds | full |
| HLR-2103/1 | present_labels[196..80] | test_TC_6038_present_view3_labels_and_marker_colours; test_TC_6039_present_label_shed_and_long_labels | full |
| LLR-2103.1/1 | present_labels[196..80] | test_TC_6038_present_view3_labels_and_marker_colours; test_TC_6039_present_label_shed_and_long_labels | full |
| HLR-1001/1 | present_headers | test_TC_6043_r_opens_lens_view1_and_view3_headers; test_TC_6044_view12_project_ids_foreign_header_and_no_mark; test_AT_5635_r_presents_the_lens | full |
| LLR-1001.2/1 | present_headers | test_TC_6043_r_opens_lens_view1_and_view3_headers; test_TC_6044_view12_project_ids_foreign_header_and_no_mark; test_AT_5635_r_presents_the_lens | full |
| HLR-4501/1 | deck.lanes, present_headers.file_* | test_TC_6047_deck_lanes_order_names_and_reports_folder; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-4501.1/1 | present_headers.file_* | test_TC_6047_deck_lanes_order_names_and_reports_folder; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-4501.2/1 | deck.reports_folder_* | test_TC_6047_deck_lanes_order_names_and_reports_folder; test_AT_5636_x_exports_the_lens_deck | full |
| LLR-4501.7/1 | deck.lanes | test_TC_6047_deck_lanes_order_names_and_reports_folder; test_TC_6050_deck_view12_holds_only_presented_project_and_lane | full |
| LLR-4501.3/1 | goldens.present | test_TC_6054_no_lens_goldens_unchanged | full |
| LLR-4501.4/1 | goldens.present | test_TC_6054_no_lens_goldens_unchanged | full |
| HLR-4654/1 | goldens.present | test_TC_6054_no_lens_goldens_unchanged | full |
| LLR-4654.1/1 | goldens.present | test_TC_6054_no_lens_goldens_unchanged | full |
| HLR-4502/1 | deck.slides, deck.excluded_projects_absent | test_TC_6051_deck_holds_only_the_lens_projects | full |
| LLR-4502.1/1 | deck.excluded_projects_absent | test_TC_6051_deck_holds_only_the_lens_projects | full |
| HLR-3106.1/1 | hostile.deck_raw_script | test_TC_6052_deck_escapes_hostile_board_and_project; test_AT_5638_hostile_and_wide_text | full |
| LLR-3106.1/1 | hostile.deck_raw_script | test_TC_6052_deck_escapes_hostile_board_and_project; test_AT_5638_hostile_and_wide_text | full |
| HLR-2606/1 | marks_head | test_TC_6063_marks_manager_head_names_percent; test_AT_5639_key_delivery_and_marks_head | full |
| LLR-2606.3/1 | marks_head | test_TC_6063_marks_manager_head_names_percent; test_AT_5639_key_delivery_and_marks_head | full |
| HLR-2607/1 | deck.overview_boards | test_TC_6049_deck_overview_and_cover_group_by_origin_board | full |
| HLR-2608/1 | deck.slides | test_TC_6051_deck_holds_only_the_lens_projects | full |
