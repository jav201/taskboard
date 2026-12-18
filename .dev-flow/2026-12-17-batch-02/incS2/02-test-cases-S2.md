# Test cases — incS2, quick add on `a` (US-5652)

Cases for HLR-5661..5669 and LLR-5661.1..5669.4, one row per alternative of a
requirement. Expected values come from `.dev-flow/2026-12-17-batch-02/incS2/examples/examples.json`
(never retyped). Tests live in `tests/test_quick_add.py`; the re-baselined base
tests are `tests/test_app.py`, `tests/test_modal_keys.py`, `tests/test_edit_window.py`,
`tests/test_added_list.py`, `tests/test_capture_view.py`, `tests/test_date_echo.py`,
`tests/test_date_echo_app.py`, `tests/test_date_words_dialogs.py`,
`tests/test_emoji_picker.py`, `tests/test_marks_manager.py`, `tests/test_milestones.py`,
`tests/test_present_hide.py`, `tests/test_task_created.py`,
`tests/test_team_country.py` and `tests/test_team_country_app.py`.

| Case | Example id | Test name | Full or partial |
|---|---|---|---|
| HLR-5661/1 | `placeholder`, `key_hint`, `empty_echo` | `test_AT_5661_opening_setup_and_the_seat` | partial |
| HLR-5661/2 | `key_hint` | `test_TC_6141_LLR_5661_1_a_opens_the_docked_add_strip` | full |
| HLR-5661/3 | `board bytes` | `test_TC_6142_LLR_5661_2_setup_keeps_its_own_a` | full |
| HLR-5661/4 | `empty_echo` | `test_TC_6143_LLR_5661_3_seat_gating_with_screens` | full |
| HLR-5661/5 | `key_hint`, `key_hint_80` | `test_TC_6144_LLR_5661_4_add_strip_key_hint` | full |
| HLR-5662/1 | `cases["Call the printer fri"]` | `test_AT_5662_reading_the_line` | full |
| HLR-5662/2 | `trailing_word`, `multiword_date`, `two_word_fallback` | `test_TC_6145_LLR_5662_1_longest_trailing_date_word` | full |
| HLR-5662/3 | `size_words` | `test_TC_6146_LLR_5662_2_no_date_word_keeps_whole_title` | full |
| HLR-5662/4 | `date_only` | `test_TC_6147_LLR_5662_3_date_only_line_is_the_title` | full |
| HLR-5662/5 | `not_trailing` | `test_TC_6148_LLR_5662_4_not_trailing_date_stays_in_title` | full |
| HLR-5663/1 | `cases["Call the printer"]`, `cases["Call the printer fri"]` | `test_AT_5663_the_live_echo` | full |
| HLR-5663/2 | `markup.case.echo` | `test_TC_6152_LLR_5663_4_live_echo_inert_and_markup_inert` | full |
| HLR-5663/3 | `empty_echo` | `test_TC_6151_LLR_5663_3_empty_echo` | full |
| HLR-5663/4 | `key_hint` | `test_TC_6144_LLR_5661_4_add_strip_key_hint` | full |
| HLR-5663/5 | `echo_cut` | `test_TC_6176_LLR_5663_5_echo_cut_at_widths` | full |
| HLR-5664/1 | `cases["Call the printer fri"]` | `test_AT_5664_enter_creates` | full |
| HLR-5664/2 | `landing.selected`, `landing.focused`, `landing.inbox` | `test_TC_6154_LLR_5664_2_landing_project_phase_defaults` | full |
| HLR-5664/3 | `task_defaults` | `test_TC_6153_LLR_5664_1_enter_creates_one_task_stamped` | full |
| HLR-5664/4 | `cases["Call the printer"].outcome` | `test_TC_6156_LLR_5664_4_outcome_text` | full |
| HLR-5665/1 | `empty_refusal` | `test_AT_5665_empty_refusal_and_esc` | full |
| HLR-5665/2 | `board bytes` | `test_TC_6158_LLR_5665_2_esc_closes_unchanged` | full |
| HLR-5665/3 | `empty_refusal` | `test_TC_6157_LLR_5665_1_empty_refusal_in_place` | full |
| HLR-5666/1 | `prefill["Call the printer fri"]` | `test_AT_5666_tab_opens_the_prefilled_form` | partial |
| HLR-5666/2 | `prefill`, `landing` | `test_TC_6159_LLR_5666_1_tab_opens_prefilled_new_task_modal` | full |
| HLR-5666/3 | `task_defaults`, `landing` | `test_TC_6160_LLR_5666_2_modal_defaults_ids_and_key_line` | partial |
| HLR-5666/4 | `prefill["Call the printer fri"]` | `test_TC_6161_LLR_5666_3_modal_save_creates_without_undo` | full |
| HLR-5666/5 | `board bytes` | `test_TC_6162_LLR_5666_4_modal_esc_cancels_cleanly` | full |
| HLR-5666/6 | `hostile.control`, `hostile.crlf`, `size.paste_10000` | `test_TC_6163_LLR_5666_5_hostile_prefill_is_cleaned` | full |
| HLR-5667/1 | `cases["Call the printer"].outcome` | `test_AT_5667_undo` | full |
| HLR-5667/2 | `board bytes` | `test_TC_6164_LLR_5667_1_one_undo_entry_per_commit` | full |
| HLR-5667/3 | `board bytes` | `test_TC_6165_LLR_5667_2_u_removes_created_and_skips_stale` | full |
| HLR-5667/4 | `landing.inbox` | `test_TC_6166_LLR_5667_3_modal_save_stays_outside_undo` | full |
| HLR-5668/1 | `hostile.control` | `test_AT_5668_hostile_input` | partial |
| HLR-5668/2 | `hostile.control`, `hostile.control_esc` | `test_TC_6167_LLR_5668_1_controls_removed` | full |
| HLR-5668/3 | `hostile.crlf`, `hostile.lf`, `hostile.leading_break`, `hostile.tab` | `test_TC_6168_LLR_5668_2_line_breaks_read_as_space` | full |
| HLR-5668/4 | `size.keep_199`, `size.cut_204`, `size.paste_10000` | `test_TC_6169_LLR_5668_3_cap_at_strip_max_chars` | full |
| HLR-5668/5 | `out_of_range` | `test_TC_6170_LLR_5668_4_out_of_range_trailing_word` | full |
| HLR-5668/6 | `unicode` | `test_TC_6171_LLR_5668_5_unicode_kept_literally` | full |
| HLR-5669/1 | `cases["aba"]` | `test_AT_5669_key_reach_and_routing` | partial |
| HLR-5669/2 | `cases["aba"]` | `test_TC_6172_LLR_5669_1_printable_keys_and_seat_release` | full |
| HLR-5669/3 | `key_hint` | `test_TC_6173_LLR_5669_2_tab_does_not_toggle_layout` | full |
| HLR-5669/4 | `key_hint` | `test_TC_6174_LLR_5669_3_esc_keeps_search_and_focus` | full |
| HLR-5669/5 | `key_bar` | `test_TC_6175_LLR_5669_4_keymap_and_key_bar_unchanged` | partial |
| LLR-5661.1/1 | `placeholder`, `empty_echo` | `test_TC_6141_LLR_5661_1_a_opens_the_docked_add_strip` | full |
| LLR-5661.1/2 | `placeholder`, `empty_echo` | `test_TC_6141_LLR_5661_1_a_opens_the_docked_add_strip` | full |
| LLR-5661.2/1 | `board bytes` | `test_TC_6142_LLR_5661_2_setup_keeps_its_own_a` | full |
| LLR-5661.2/2 | `board bytes` | `test_TC_6142_LLR_5661_2_setup_keeps_its_own_a` | full |
| LLR-5661.2/3 | `board bytes` | `test_TC_6142_LLR_5661_2_setup_keeps_its_own_a` | full |
| LLR-5661.3/1 | `board bytes` | `test_TC_6143_LLR_5661_3_seat_gating_with_screens` | full |
| LLR-5661.3/2 | `board bytes` | `test_TC_6143_LLR_5661_3_seat_gating_with_screens` | full |
| LLR-5661.3/3 | `board bytes` | `test_TC_6143_LLR_5661_3_seat_gating_with_screens` | full |
| LLR-5661.3/4 | `board bytes` | `test_TC_6143_LLR_5661_3_seat_gating_with_screens` | full |
| LLR-5661.4/1 | `key_hint` | `test_TC_6144_LLR_5661_4_add_strip_key_hint` | full |
| LLR-5661.4/2 | `key_hint_80` | `test_TC_6144_LLR_5661_4_add_strip_key_hint` | full |
| LLR-5662.1/1 | `trailing_word` | `test_TC_6145_LLR_5662_1_longest_trailing_date_word` | full |
| LLR-5662.1/2 | `multiword_date` | `test_TC_6145_LLR_5662_1_longest_trailing_date_word` | full |
| LLR-5662.1/3 | `two_word_fallback` | `test_TC_6145_LLR_5662_1_longest_trailing_date_word` | full |
| LLR-5662.2/1 | `cases["Call the printer ASAP"]` | `test_TC_6146_LLR_5662_2_no_date_word_keeps_whole_title` | full |
| LLR-5662.2/2 | `size_words["Call the printer 5"]` | `test_TC_6146_LLR_5662_2_no_date_word_keeps_whole_title` | full |
| LLR-5662.2/3 | `size_words["Call the printer 3d"]` | `test_TC_6146_LLR_5662_2_no_date_word_keeps_whole_title` | full |
| LLR-5662.3/1 | `date_only["fri"]` | `test_TC_6147_LLR_5662_3_date_only_line_is_the_title` | full |
| LLR-5662.3/2 | `date_only["2026-12-18"]` | `test_TC_6147_LLR_5662_3_date_only_line_is_the_title` | full |
| LLR-5662.3/3 | `date_only["+3d"]` | `test_TC_6147_LLR_5662_3_date_only_line_is_the_title` | full |
| LLR-5662.3/4 | `date_only["jan 11"]` | `test_TC_6147_LLR_5662_3_date_only_line_is_the_title` | full |
| LLR-5662.4/1 | `not_trailing["fri call the printer"]` | `test_TC_6148_LLR_5662_4_not_trailing_date_stays_in_title` | full |
| LLR-5662.4/2 | `not_trailing["Call fri the printer"]` | `test_TC_6148_LLR_5662_4_not_trailing_date_stays_in_title` | full |
| LLR-5663.1/1 | `cases["Call the printer"]` | `test_TC_6149_LLR_5663_1_echo_without_due` | full |
| LLR-5663.1/2 | `cases["Call   the  printer"]` | `test_TC_6149_LLR_5663_1_echo_without_due` | full |
| LLR-5663.2/1 | `cases["Call the printer fri"]` | `test_TC_6150_LLR_5663_2_echo_with_due` | full |
| LLR-5663.2/2 | `cases["Call the printer tomorrow"]` | `test_TC_6150_LLR_5663_2_echo_with_due` | full |
| LLR-5663.2/3 | `cases["Call the printer 2027-01-05"]` | `test_TC_6150_LLR_5663_2_echo_with_due` | full |
| LLR-5663.3/1 | `empty.blank` | `test_TC_6151_LLR_5663_3_empty_echo` | full |
| LLR-5663.3/2 | `empty.spaces` | `test_TC_6151_LLR_5663_3_empty_echo` | full |
| LLR-5663.3/3 | `empty.controls_only` | `test_TC_6151_LLR_5663_3_empty_echo` | full |
| LLR-5663.4/1 | `cases["Call the printer fri"].echo` | `test_TC_6152_LLR_5663_4_live_echo_inert_and_markup_inert` | full |
| LLR-5663.4/2 | `markup.case.echo` | `test_TC_6152_LLR_5663_4_live_echo_inert_and_markup_inert` | full |
| LLR-5663.4/3 | `empty_refusal` | `test_TC_6152_LLR_5663_4_live_echo_inert_and_markup_inert` | full |
| LLR-5663.5/1 | `echo_cut.cases.long_title.cuts["196"]` | `test_TC_6176_LLR_5663_5_echo_cut_at_widths` | full |
| LLR-5663.5/2 | `echo_cut.cases.long_title.cuts["194"]` | `test_TC_6176_LLR_5663_5_echo_cut_at_widths` | full |
| LLR-5663.5/3 | `echo_cut.cases.long_title.cuts["118"]` | `test_TC_6176_LLR_5663_5_echo_cut_at_widths` | full |
| LLR-5663.5/4 | `echo_cut.cases.long_title.cuts["80"]` | `test_TC_6176_LLR_5663_5_echo_cut_at_widths` | full |
| LLR-5663.5/5 | `echo_cut.cases.cjk.cuts["196"]` | `test_TC_6176_LLR_5663_5_echo_cut_at_widths` | full |
| LLR-5663.5/6 | `echo_cut.cases.cjk.cuts["194"]` | `test_TC_6176_LLR_5663_5_echo_cut_at_widths` | full |
| LLR-5663.5/7 | `echo_cut.cases.cjk.cuts["118"]` | `test_TC_6176_LLR_5663_5_echo_cut_at_widths` | full |
| LLR-5663.5/8 | `echo_cut.cases.cjk.cuts["80"]` | `test_TC_6176_LLR_5663_5_echo_cut_at_widths` | full |
| LLR-5663.5/9 | `echo_cut.cases.long_project.cuts["196"]` | `test_TC_6176_LLR_5663_5_echo_cut_at_widths` | full |
| LLR-5663.5/10 | `echo_cut.cases.long_project.cuts["194"]` | `test_TC_6176_LLR_5663_5_echo_cut_at_widths` | full |
| LLR-5663.5/11 | `echo_cut.cases.long_project.cuts["118"]` | `test_TC_6176_LLR_5663_5_echo_cut_at_widths` | full |
| LLR-5663.5/12 | `echo_cut.cases.long_project.cuts["80"]` | `test_TC_6176_LLR_5663_5_echo_cut_at_widths` | full |
| LLR-5664.1/1 | `cases["Call the printer fri"]` | `test_TC_6153_LLR_5664_1_enter_creates_one_task_stamped` | partial |
| LLR-5664.1/2 | `cases["Call the printer"]` | `test_TC_6153_LLR_5664_1_enter_creates_one_task_stamped` | full |
| LLR-5664.2/1 | `landing.selected`, `task_defaults` | `test_TC_6154_LLR_5664_2_landing_project_phase_defaults` | full |
| LLR-5664.2/2 | `landing.focused` | `test_TC_6154_LLR_5664_2_landing_project_phase_defaults` | full |
| LLR-5664.2/3 | `landing.inbox`, `task_defaults.phase` | `test_TC_6154_LLR_5664_2_landing_project_phase_defaults` | full |
| LLR-5664.3/1 | `cases["Call the printer fri"]` | `test_TC_6155_LLR_5664_3_strip_closed_task_selected_saved` | full |
| LLR-5664.3/2 | `board bytes` | `test_TC_6155_LLR_5664_3_strip_closed_task_selected_saved` | full |
| LLR-5664.4/1 | `cases["Call the printer"].outcome` | `test_TC_6156_LLR_5664_4_outcome_text` | full |
| LLR-5664.4/2 | `cases["Call the printer fri"].outcome` | `test_TC_6156_LLR_5664_4_outcome_text` | full |
| LLR-5664.4/3 | `markup.case.outcome` | `test_TC_6156_LLR_5664_4_outcome_text` | full |
| LLR-5664.5/1 | `board bytes` | `test_TC_6178_LLR_5664_5_add_strip_save_failure_rolls_back` | full |
| LLR-5665.1/1 | `empty_refusal` | `test_TC_6157_LLR_5665_1_empty_refusal_in_place` | full |
| LLR-5665.1/2 | `empty_refusal` | `test_TC_6157_LLR_5665_1_empty_refusal_in_place` | full |
| LLR-5665.1/3 | `empty_refusal` | `test_TC_6157_LLR_5665_1_empty_refusal_in_place` | full |
| LLR-5665.2/1 | `board bytes` | `test_TC_6158_LLR_5665_2_esc_closes_unchanged` | full |
| LLR-5666.1/1 | `prefill["Call the printer fri"]` | `test_TC_6159_LLR_5666_1_tab_opens_prefilled_new_task_modal` | full |
| LLR-5666.1/2 | `prefill["Call the printer"]` | `test_TC_6159_LLR_5666_1_tab_opens_prefilled_new_task_modal` | full |
| LLR-5666.1/3 | `prefill["fri"]` | `test_TC_6159_LLR_5666_1_tab_opens_prefilled_new_task_modal` | full |
| LLR-5666.1/4 | `prefill[""]` | `test_TC_6159_LLR_5666_1_tab_opens_prefilled_new_task_modal` | full |
| LLR-5666.1/5 | `landing.selected` | `test_TC_6159_LLR_5666_1_tab_opens_prefilled_new_task_modal` | full |
| LLR-5666.1/6 | `landing.focused` | `test_TC_6159_LLR_5666_1_tab_opens_prefilled_new_task_modal` | full |
| LLR-5666.2/1 | `task_defaults`, `prefill` | `test_TC_6160_LLR_5666_2_modal_defaults_ids_and_key_line` | partial |
| LLR-5666.2/2 | `landing.focused` | `test_TC_6160_LLR_5666_2_modal_defaults_ids_and_key_line` | full |
| LLR-5666.3/1 | `landing.selected` | `test_TC_6161_LLR_5666_3_modal_save_creates_without_undo` | full |
| LLR-5666.3/2 | `landing.inbox` | `test_TC_6161_LLR_5666_3_modal_save_creates_without_undo` | full |
| LLR-5666.4/1 | `board bytes` | `test_TC_6162_LLR_5666_4_modal_esc_cancels_cleanly` | full |
| LLR-5666.5/1 | `hostile.control` | `test_TC_6163_LLR_5666_5_hostile_prefill_is_cleaned` | full |
| LLR-5666.5/2 | `hostile.crlf`, `prefill["Call the printer fri second line"]` | `test_TC_6163_LLR_5666_5_hostile_prefill_is_cleaned` | full |
| LLR-5666.5/3 | `size.paste_10000` | `test_TC_6163_LLR_5666_5_hostile_prefill_is_cleaned` | full |
| LLR-5667.1/1 | `board bytes` | `test_TC_6164_LLR_5667_1_one_undo_entry_per_commit` | full |
| LLR-5667.2/1 | `board bytes` | `test_TC_6165_LLR_5667_2_u_removes_created_and_skips_stale` | full |
| LLR-5667.2/2 | `board bytes` | `test_TC_6165_LLR_5667_2_u_removes_created_and_skips_stale` | full |
| LLR-5667.2/3 | `board bytes` | `test_TC_6165_LLR_5667_2_u_removes_created_and_skips_stale` | full |
| LLR-5667.3/1 | `landing.inbox` | `test_TC_6166_LLR_5667_3_modal_save_stays_outside_undo` | full |
| LLR-5667.4/1 | `board bytes` | `test_TC_6179_LLR_5667_4_created_undo_save_failure_rolls_back` | full |
| LLR-5668.1/1 | `hostile.control` | `test_TC_6167_LLR_5668_1_controls_removed` | full |
| LLR-5668.1/2 | `hostile.control_esc` | `test_TC_6167_LLR_5668_1_controls_removed` | full |
| LLR-5668.2/1 | `hostile.crlf` | `test_TC_6168_LLR_5668_2_line_breaks_read_as_space` | full |
| LLR-5668.2/2 | `hostile.lf` | `test_TC_6168_LLR_5668_2_line_breaks_read_as_space` | full |
| LLR-5668.2/3 | `hostile.leading_break`, `hostile.tab` | `test_TC_6168_LLR_5668_2_line_breaks_read_as_space` | full |
| LLR-5668.2/4 | `hostile.crlf` | `test_TC_6168_LLR_5668_2_line_breaks_read_as_space` | full |
| LLR-5668.3/1 | `size.keep_199` | `test_TC_6169_LLR_5668_3_cap_at_strip_max_chars` | full |
| LLR-5668.3/2 | `size.cut_204` | `test_TC_6169_LLR_5668_3_cap_at_strip_max_chars` | full |
| LLR-5668.3/3 | `size.paste_10000` | `test_TC_6169_LLR_5668_3_cap_at_strip_max_chars` | full |
| LLR-5668.4/1 | `out_of_range["Call the printer +9999d"]` | `test_TC_6170_LLR_5668_4_out_of_range_trailing_word` | full |
| LLR-5668.4/2 | `out_of_range["Call the printer 2049-01-01"]` | `test_TC_6170_LLR_5668_4_out_of_range_trailing_word` | partial |
| LLR-5668.5/1 | `unicode["Llamar a Lucía"]`, `unicode["Llamar a Lucía mañana"]` | `test_TC_6171_LLR_5668_5_unicode_kept_literally` | full |
| LLR-5668.5/2 | `unicode["Comprar 🎂"]` | `test_TC_6171_LLR_5668_5_unicode_kept_literally` | full |
| LLR-5669.1/1 | `cases["aba"]` | `test_TC_6172_LLR_5669_1_printable_keys_and_seat_release` | full |
| LLR-5669.1/2 | `board bytes` | `test_TC_6172_LLR_5669_1_printable_keys_and_seat_release` | full |
| LLR-5669.1/3 | `cases["aba"].echo` | `test_TC_6172_LLR_5669_1_printable_keys_and_seat_release` | full |
| LLR-5669.1/4 | `board bytes` | `test_TC_6172_LLR_5669_1_printable_keys_and_seat_release` | full |
| LLR-5669.2/1 | `key_hint` | `test_TC_6173_LLR_5669_2_tab_does_not_toggle_layout` | full |
| LLR-5669.3/1 | `key_hint` | `test_TC_6174_LLR_5669_3_esc_keeps_search_and_focus` | full |
| LLR-5669.4/1 | `keymap rows` | `test_TC_6175_LLR_5669_4_keymap_and_key_bar_unchanged` | full |
| LLR-5669.4/2 | `key_bar` | `test_TC_6175_LLR_5669_4_keymap_and_key_bar_unchanged` | partial |
| LLR-5669.4/3 | `key_bar.views.swimlanes.118` | `test_TC_6175_LLR_5669_4_keymap_and_key_bar_unchanged` | partial |
| LLR-5669.4/4 | `key_bar.views.kanban.196` | `test_TC_6175_LLR_5669_4_keymap_and_key_bar_unchanged` | full |
| HLR-001/1 | `task_defaults`, `prefill` | `test_TC_6160_LLR_5666_2_modal_defaults_ids_and_key_line` | partial |
| HLR-1103/1 | `cases["Call the bank"].outcome` | `test_TC_6165_LLR_5667_2_u_removes_created_and_skips_stale` | full |
| HLR-2407/1 | `key_hint` | `test_AT_2407_alt_s_saves_and_letters_type` | full |
| HLR-4301/1 | `cases["Call the printer fri"]` | `test_TC_6153_LLR_5664_1_enter_creates_one_task_stamped` | full |
| HLR-5404/1 | `date prompt` | `test_TC_6142_LLR_5661_2_setup_keeps_its_own_a` | full |
| HLR-5506/1 | `capture seat` | `test_TC_6143_LLR_5661_3_seat_gating_with_screens` | full |
| LLR-202.1/1 | `key_bar` | `test_TC_6175_LLR_5669_4_keymap_and_key_bar_unchanged` | full |
| LLR-2503.2/1 | `prefill["Call the printer fri"]` | `test_TC_6159_LLR_5666_1_tab_opens_prefilled_new_task_modal` | full |
| LLR-2706.3/1 | `directory re-read` | `test_AT_2706_the_directories_stay_fresh` | partial |
| LLR-4301.2/1 | `cases["Call the printer fri"]` | `test_TC_6153_LLR_5664_1_enter_creates_one_task_stamped` | full |
| LLR-4301.2/2 | `TC-4302` | `test_TC_4302_a_task_added_in_the_editor_is_stamped` | full |
| LLR-4303.21/1 | `Added list seat` | `test_TC_4341_added_list_is_refused_under_a_modal` | full |
| LLR-2503.2/2 | `AT-2503` | `test_AT_2503_at_an_enter_writes_the_handle_and_the_preview_the_name` | full |
| LLR-2503.2/3 | `task_defaults`, `prefill` | `test_TC_6160_LLR_5666_2_modal_defaults_ids_and_key_line` | full |
| LLR-2503.2/4 | `people directory` | `test_LLR_2503_2_tab_modal_keeps_the_people_directory` | full |
