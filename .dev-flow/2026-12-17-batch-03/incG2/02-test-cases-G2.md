# Test cases — incG2, the entry log on `E` (batch 2026-12-17-batch-03)

Requirements: `incG2/01-requirements.md` (they win). Examples: `incG2/examples/examples.json`
(every expected value is read from it; none is retyped). Inputs (the fixture stages, entries,
people, tasks, hostile stored values, and every typed line with the selection it was computed
with) are read from the committed `incG2/examples/compute_examples.py` by `ast` (its literal
definitions only), so no line or selection is retyped either. E4 tester: Claude (Opus 5.5), on
the BASE worktree `taskboard-wt/g2-test` (no implementation seen).

Test files (all new; no existing test changed):

| key | file | layer |
|---|---|---|
| L | `tests/test_entries.py` | layer 0: `entries.project_entries`, `open_roadblocks`, `stage_blocked`, `day_label`, `mon_d`, `parse_entry`, `current_stage`, `entry_target`; `strip.echo_entry`/`EntryPlan`; `KEYMAP`/`key_bar_plain`; `clean_line` |
| A | `tests/test_entries_app.py` | pilot: `E`, typed/pasted lines, terminal key names, `esc`/`enter`/`ctrl+m`/`tab`/`shift+tab`, `u`; incG1's project form (`P` → `e`, `alt+x`, `alt+s`) for the deleted stage; `Board.save`/`save_atomic` made to raise `PermissionError` |
| F | `tests/entries_fixture.py` | shared seams: examples loader, `ast` input reader, frozen TODAY, clipboard recorders, `nothing_sent`, raw board + `people.json` writers, pilot helpers, `SaveSpy` |

Seams are lazy (`need()` = `importlib.import_module` + `getattr` inside the test body), so both
files collect on base and every node fails on its own. Selections are set through incG3's one
seam `app.stage_sel` directly (R-E3-3, as the AT preamble says) and through
`selected_task_id`/`focused_project_id`. No real clipboard (`no_clipboard`, autouse), no network
(`nothing_sent`), `Path.home()` faked by `tests/conftest.py`, boards under `tmp_path`.

Full / partial (card rule 3): *full* = the product itself produces what the test asserts, through
the route the requirement's Validation names (a pure function at layer 0 where the requirement
validates it there; the keys through the pilot otherwise). *partial* = a stand-in route, shipped
code the increment does not change, or evidence no pytest can produce.

A finding that shaped the pilot cases: the app's `_select_first` puts the selection on the first
visible task whenever one exists, so "no selection" is reachable only on a board with no task;
every pilot case that needs no selection runs on such a board (`tasks=[]`).

E4 integration of incG3+incG4 (conductor ruling on the integrator's proposal, E4 hand-back
`incG3/evidence/e4-integration.md` item 9): with incG3 landed, `stage_sel` lives only in the stage
gantt and is healed to the rows it draws (a stage, a task, an OPEN roadblock; LLR-5729.1), so a
selected note (`e5`), a resolved roadblock (`e3`) or an unknown stage (`nope`) cannot reach `E`.
Those premises stay at layer 0 only (L: pure calls of `entry_target`/`echo_entry`/`entry_outcome`
with that selection); each pilot case re-expresses them on a row the gantt draws, with the same
target, selected with the keys (`3`, then `down`/`up`): `e3`/`e5` on their stage row `s2`, and the
unknown stage on the `t-ghost` task row, whose stage `s9` is an unknown stage id too.

## Cases

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-5711/1 | `stored.roadblock`, `hostile_read.*` | A::test_tc_6341_a_roadblock_commit_writes_one_ten_key_object; A::test_at_5711_hostile_board_files_open_and_read_safely | full |
| HLR-5712/1 | `open_roadblocks`, `stage_blocked` | A::test_at_5712_open_roadblocks_and_a_resolution_through_E | full |
| HLR-5713/1 | `key_row`, `placeholder`, `cue`, `hint.*` | A::test_tc_6349_E_opens_one_docked_entry_strip; A::test_tc_6350_echo_and_hint_rows_at_196 | full |
| HLR-5714/1 | `parse` | A::test_at_5714_the_grammar_through_the_strip; L::test_hlr_5714_echo_is_pure | full |
| HLR-5715/1 | `echo.roadblock_owner_mail`, `echo.roadblock_no_owner_default`, `messages.*` | A::test_at_5715_owner_stakeholders_and_the_default_follow_up | full |
| HLR-5716/1 | `plans.followup`, `plans.resolved`, `ghost.*` | A::test_tc_6361_a_follow_up_commit_on_e4; A::test_tc_6362_resolving_e6_leaves_s3_blocked_by_e4; A::test_tc_6379_a_stage_deleted_in_the_form_keeps_its_roadblocks_workable | full |
| HLR-5717/1 | `targets`, `plans.note_s2`, `plans.task_fields` | A::test_tc_6364_tc_6366_a_note_lands_on_the_selected_entrys_stage; A::test_tc_6367_a_task_line_creates_one_task_in_the_stage | full |
| HLR-5719/1 | `outcomes.*`, `undo.*`, `messages.save_failure_prefix` | A::test_tc_6373_tc_6374_every_kind_outcome_then_its_undo; A::test_tc_6375_a_failed_save_on_commit_rolls_back | full |
| LLR-5711.1/1 | (no-entry board) | L::test_tc_6341_a_board_with_no_entries_keeps_its_bytes | full |
| LLR-5711.1/2 | `stored.roadblock`, `constants.entry_keys` | A::test_tc_6341_a_roadblock_commit_writes_one_ten_key_object | full |
| LLR-5711.1/3 | (`p-app` gains no key) | A::test_tc_6341_a_roadblock_commit_writes_one_ten_key_object | full |
| LLR-5711.2/1 | fixture ids (stored order) | L::test_tc_6342_the_one_reader_keeps_stored_order_and_shape | full |
| LLR-5711.2/2 | `stored.*`, `open_roadblocks.e4.entry`, `constants.entry_keys`, `.entry_kinds` | L::test_tc_6342_the_one_reader_keeps_stored_order_and_shape | full |
| LLR-5711.2/3 | `stored.with_no_owner` (owner null) | L::test_tc_6342_the_one_reader_keeps_stored_order_and_shape | full |
| LLR-5711.3/1 | `hostile_read.not_a_list` | L::test_tc_6343_an_unreadable_stored_value_reads_as_no_entries | full |
| LLR-5711.3/2 | `hostile_read.non_dicts` | L::test_tc_6343_an_unreadable_stored_value_reads_as_no_entries | full |
| LLR-5711.3/3 | `hostile_read.bad_kind` | L::test_tc_6343_an_unreadable_stored_value_reads_as_no_entries | full |
| LLR-5711.3/4 | `hostile_read.bad_at` | L::test_tc_6343_an_unreadable_stored_value_reads_as_no_entries | full |
| LLR-5711.3/5 | `hostile_read.no_id` | L::test_tc_6343_an_unreadable_stored_value_reads_as_no_entries | full |
| LLR-5711.3/6 | `hostile_read.duplicate_id` | L::test_tc_6343_an_unreadable_stored_value_reads_as_no_entries | full |
| LLR-5711.3/7 | `hostile_read.over_max_len` | L::test_tc_6343_an_unreadable_stored_value_reads_as_no_entries | full |
| LLR-5711.3/8 | `hostile_read.at_max_len`, `constants.entries_max` | L::test_tc_6343_an_unreadable_stored_value_reads_as_no_entries | full |
| LLR-5711.3/9 | `hostile_read.none_project_len` | L::test_tc_6343_an_unreadable_stored_value_reads_as_no_entries | full |
| LLR-5711.3/10 | `hostile_read.non_project_len` | L::test_tc_6343_an_unreadable_stored_value_reads_as_no_entries | full |
| LLR-5711.3/11 | `hostile_read.*` from board files, app open | A::test_at_5711_hostile_board_files_open_and_read_safely | full |
| LLR-5711.4/1 | `hostile_read.hostile_fields`, `.hostile_fields_text_len`, `constants.entry_field_max` | L::test_tc_6344_a_hostile_field_is_coerced | full |
| LLR-5711.4/2 | `hostile_read.hostile_fields` from a board file | A::test_at_5711_hostile_board_files_open_and_read_safely | full |
| LLR-5712.1/1 | `open_roadblocks` (ids `e4`, `e6` in order) | L::test_tc_6345_open_roadblocks_in_stored_order | full |
| LLR-5712.1/2 | `open_roadblocks.e4` | L::test_tc_6345_open_roadblocks_in_stored_order | full |
| LLR-5712.1/3 | `open_roadblocks.e6` | L::test_tc_6345_open_roadblocks_in_stored_order | full |
| LLR-5712.1/4 | `open_roadblocks_types`; `e3` absent | L::test_tc_6345_open_roadblocks_in_stored_order | full |
| LLR-5712.1/5 | `latest_followup.out_of_order`, `latest_followup.same_day` (E3-G2-10, conductor ruling at E4: latest `at`, ties by stored order) | L::test_tc_6345_e3_g2_10_the_latest_follow_up_is_the_latest_written | full |
| LLR-5712.1/6 | `open_roadblocks` on the opened board | A::test_at_5712_open_roadblocks_and_a_resolution_through_E | full |
| LLR-5712.2/1 | `silent_by_today.e4.2026-12-14` | L::test_tc_6346_silent_days_count_only_unanswered_passed_dates | full |
| LLR-5712.2/2 | `silent_by_today.e4.2026-12-15` | L::test_tc_6346_silent_days_count_only_unanswered_passed_dates | full |
| LLR-5712.2/3 | `silent_by_today.e4.2026-12-16` | L::test_tc_6346_silent_days_count_only_unanswered_passed_dates | full |
| LLR-5712.2/4 | `silent_by_today.e4.2026-12-17` | L::test_tc_6346_silent_days_count_only_unanswered_passed_dates | full |
| LLR-5712.2/5 | `silent_by_today.e6.2026-12-17` | L::test_tc_6346_silent_days_count_only_unanswered_passed_dates | full |
| LLR-5712.2/6 | `silent_by_today.e6.2026-12-18` | L::test_tc_6346_silent_days_count_only_unanswered_passed_dates | full |
| LLR-5712.2/7 | `silent_by_today.e6.2026-12-19` | L::test_tc_6346_silent_days_count_only_unanswered_passed_dates | full |
| LLR-5712.2/8 | `silent_after_due_followed` | L::test_tc_6346_silent_days_count_only_unanswered_passed_dates | full |
| LLR-5712.3/1 | `stage_blocked.s1` | L::test_tc_6347_a_stage_is_blocked_only_by_its_open_roadblocks | full |
| LLR-5712.3/2 | `stage_blocked.s2` | L::test_tc_6347_a_stage_is_blocked_only_by_its_open_roadblocks | full |
| LLR-5712.3/3 | `stage_blocked.s3` | L::test_tc_6347_a_stage_is_blocked_only_by_its_open_roadblocks | full |
| LLR-5712.3/4 | `stage_blocked.s4` | L::test_tc_6347_a_stage_is_blocked_only_by_its_open_roadblocks | full |
| LLR-5712.3/5 | `stage_blocked.sx` | L::test_tc_6347_a_stage_is_blocked_only_by_its_open_roadblocks | full |
| LLR-5712.3/6 | `stage_blocked.null` | L::test_tc_6347_a_stage_is_blocked_only_by_its_open_roadblocks | full |
| LLR-5712.3/7 | `ghost.deleted_stage`, `ghost.stage_blocked_s3`, `ghost.open_roadblocks` | L::test_tc_6347_a_stage_is_blocked_only_by_its_open_roadblocks | full |
| LLR-5712.3/8 | `stage_blocked` on the opened board; `s3` still blocked after `r:` on `e6` | A::test_at_5712_open_roadblocks_and_a_resolution_through_E | full |
| LLR-5713.1/1 | `key_row` (one row, right after `add_task`; `e` stays Edit) | L::test_tc_6348_the_e_row_in_keymap | full |
| LLR-5713.1/2 | `key_token` after `a Add` in `key_bar_plain` (swimlanes, gantt, kanban); `app_bindings()` | L::test_tc_6348_the_e_row_in_keymap | full |
| LLR-5713.1/3 | `key_token` in the painted key bar | A::test_tc_6348_the_key_bar_shows_E_Entry | full |
| LLR-5713.2/1 | `placeholder` — `E` on the gantt: one entry strip, empty, focused, docked, no modal | A::test_tc_6349_E_opens_one_docked_entry_strip | full |
| LLR-5713.2/2 | `placeholder` — `E` on the kanban | A::test_tc_6349_E_opens_one_docked_entry_strip | full |
| LLR-5713.2/3 | `E` again, `E` over the due strip and the add strip → one strip | A::test_tc_6349_E_opens_one_docked_entry_strip | full |
| LLR-5713.2/4 | `E` over the home, a modal, the capture view, the Added list → no strip | A::test_tc_6349_E_opens_no_strip_over_another_screen | full |
| LLR-5713.2/5 | `action_entry_strip()` called twice → ONE strip (the one-strip guard with no key check in front: R-E4-1 F-1, HLR-5713's NC) | A::test_tc_6349_a_second_entry_strip_action_mounts_no_second_strip | full |
| LLR-5713.3/1 | `echo.state_only_cue` | A::test_tc_6350_echo_and_hint_rows_at_196 | full |
| LLR-5713.3/2 | `echo.partial_cue` | A::test_tc_6350_echo_and_hint_rows_at_196 | full |
| LLR-5713.3/3 | `echo.empty_no_target` (two-project board) | A::test_tc_6350_hint_and_no_target_at_118_and_80 | full |
| LLR-5713.3/4 | `echo.empty_single_cue` (one-project board) | A::test_tc_6350_one_project_board_shows_the_cue | full |
| LLR-5713.3/5 | `hint.plain_194` (196 columns) | A::test_tc_6350_echo_and_hint_rows_at_196 | full |
| LLR-5713.3/6 | `hint.plain_118` | A::test_tc_6350_hint_and_no_target_at_118_and_80[118] | full |
| LLR-5713.3/7 | `hint.plain_80` | A::test_tc_6350_hint_and_no_target_at_118_and_80[80] | full |
| LLR-5713.3/8 | `echo_cut.cut_194`, `.cut_194_len` | A::test_tc_6350_a_long_echo_is_cut_with_an_ellipsis[194] | full |
| LLR-5713.3/9 | `echo_cut.cut_80`, `.cut_80_len` | A::test_tc_6350_a_long_echo_is_cut_with_an_ellipsis[80] | full |
| LLR-5713.3/10 | markup-inert echo (`[bold]` stays literal; HLR-5676) | A::test_tc_6350_echo_and_hint_rows_at_196 | full |
| LLR-5713.4/1 | `esc` closes unchanged; focus and selection kept; no `focus_exit` | A::test_tc_6351_esc_closes_enter_and_ctrl_m_commit_tab_stays | full |
| LLR-5713.4/2 | `enter` commits one entry, no `TaskDetails` | A::test_tc_6351_esc_closes_enter_and_ctrl_m_commit_tab_stays | full |
| LLR-5713.4/3 | `ctrl+m` commits one entry | A::test_tc_6351_esc_closes_enter_and_ctrl_m_commit_tab_stays | full |
| LLR-5713.4/4 | `tab`/`shift+tab` keep focus on the input | A::test_tc_6351_esc_closes_enter_and_ctrl_m_commit_tab_stays | full |
| LLR-5713.5/1 | `clean.crlf` | L::test_tc_6352_one_cleaning_rule_and_one_cap | partial (shipped `clean_line`) |
| LLR-5713.5/2 | `clean.control` | L::test_tc_6352_one_cleaning_rule_and_one_cap | partial (shipped `clean_line`) |
| LLR-5713.5/3 | `clean.tabs` | L::test_tc_6352_one_cleaning_rule_and_one_cap | partial (shipped `clean_line`) |
| LLR-5713.5/4 | `clean.unicode` | L::test_tc_6352_one_cleaning_rule_and_one_cap | partial (shipped `clean_line`) |
| LLR-5713.5/5 | `clean.long_len`, `constants.strip_max_chars` | L::test_tc_6352_one_cleaning_rule_and_one_cap | partial (shipped `clean_line`) |
| LLR-5713.5/6 | `clean.long_tail` | L::test_tc_6352_one_cleaning_rule_and_one_cap | partial (shipped `clean_line`) |
| LLR-5713.5/7 | `clean.*` pasted into the entry strip | A::test_tc_6352_pasted_and_long_lines_are_cleaned | full |
| LLR-5713.5/8 | `clean.unicode` kept literally in the plan/echo (no date-strip refusal) | L::test_tc_6352_unicode_stays_literal_in_the_plan | full |
| LLR-5713.5/9 | E3 addendum E3-G2-21: `entries`/`strip` import in either order | L::test_llr_5713_5_entries_and_strip_import_in_either_order | full (addendum) |
| LLR-5713.6/1 | `parse["b: api caída @maria next fri +jlo"].cleaned` typed by key names `colon`/`at`/`plus`/letters/`space`/`í` | A::test_tc_6353_terminal_key_names_type_text_and_run_no_seat_action | full |
| LLR-5713.6/2 | `enter` commits the row; no seat action runs | A::test_tc_6353_terminal_key_names_type_text_and_run_no_seat_action | full |
| LLR-5713.6/3 | §8 Windows key record | requirements §8 (Textual 8.2.8 source) | partial — no Windows console under pytest (G-1) |
| LLR-5714.1/1 | `parse["b: api caída @maria next fri +jlo"]` | L::test_tc_6354_the_kind_word | full |
| LLR-5714.1/2 | `parse["bloqueo: api caída @maria"]` | L::test_tc_6354_the_kind_word | full |
| LLR-5714.1/3 | `parse["nota: acme pide facturación"]` | L::test_tc_6354_the_kind_word | full |
| LLR-5714.1/4 | `parse["tarea: revisar contrato"]` | L::test_tc_6354_the_kind_word | full |
| LLR-5714.1/5 | `parse["resuelto: servidor de QA reinstalado"]` | L::test_tc_6354_the_kind_word | full |
| LLR-5714.1/6 | `parse["resolve: servidor de QA reinstalado"]` (R-E5-4: a note, the word kept) | L::test_tc_6354_the_kind_word | full |
| LLR-5714.1/7 | `parse["B: mayúscula"]` | L::test_tc_6354_the_kind_word | full |
| LLR-5714.1/8 | `parse["x: no es tipo"]` | L::test_tc_6354_the_kind_word | full |
| LLR-5714.1/9 | `parse["el proveedor no entrega la API"]` | L::test_tc_6354_the_kind_word | full |
| LLR-5714.1/10 | every `parse` row through the strip | A::test_at_5714_the_grammar_through_the_strip | full |
| LLR-5714.1/11 | `parse["roadblock: …"]`, `["note: …"]`, `["task: …"]`, `["resolved: …"]` (R-E5-4) | L::test_tc_6354_only_the_exact_kind_words_are_kinds | full |
| LLR-5714.1/12 | `parse["Re: …"]`, `["No: …"]`, `["Ta: …"]`, `["block: …"]`, `["bloq: …"]`, `["res: …"]` (R-E5-4) | L::test_tc_6354_only_the_exact_kind_words_are_kinds | full |
| LLR-5714.1/13 | `echo.re_on_roadblock` (on `e4`), `echo.no_on_stage` (on `s3`) (R-E5-4) | L::test_tc_6354_only_the_exact_kind_words_are_kinds | full |
| LLR-5714.2/1 | `parse["b: api caída @maria next fri +jlo"]` | L::test_tc_6355_owner_stakeholders_next_due_and_text | full |
| LLR-5714.2/2 | `parse["t: probar pagos en sandbox fri +jlopez"]` | L::test_tc_6355_owner_stakeholders_next_due_and_text | full |
| LLR-5714.2/3 | `parse["t: llamar jan 11"]` | L::test_tc_6355_owner_stakeholders_next_due_and_text | full |
| LLR-5714.2/4 | `parse["t: revisar contrato"]` | L::test_tc_6355_owner_stakeholders_next_due_and_text | full |
| LLR-5714.2/5 | `parse["n: ácido"]` | L::test_tc_6355_owner_stakeholders_next_due_and_text | full |
| LLR-5714.2/6 | every `parse` row through `entries.parse_entry` | L::test_at_5714_every_parse_row | full |
| LLR-5714.3/1 | `parse["b: con next no fecha @maria"]` | L::test_tc_6356_an_unreadable_date_word_stays_in_the_text | full |
| LLR-5714.3/2 | `parse["n: texto next"]` | L::test_tc_6356_an_unreadable_date_word_stays_in_the_text | full |
| LLR-5714.3/3 | `parse["t: mañana"]` | L::test_tc_6356_an_unreadable_date_word_stays_in_the_text | full |
| LLR-5714.3/4 | `parse["t: llamar 9999-12-31"]` | L::test_tc_6356_an_unreadable_date_word_stays_in_the_text | full |
| LLR-5714.4/1 | `echo.state_only_cue` | L::test_tc_6357_a_blank_text_shows_the_cue_unless_resolved | full |
| LLR-5714.4/2 | `echo.partial_cue` | L::test_tc_6357_a_blank_text_shows_the_cue_unless_resolved | full |
| LLR-5714.4/3 | `b:` → `messages.cue` | L::test_tc_6357_a_blank_text_shows_the_cue_unless_resolved | full |
| LLR-5714.4/4 | `plans.resolved_blank`, `echo.resolve_blank_stays_blocked` | L::test_tc_6357_a_blank_text_shows_the_cue_unless_resolved | full |
| LLR-5714.4/5 | Enter on the cue writes nothing, strip open; blank `r:` commits `stored.resolved` | A::test_at_5714_the_grammar_through_the_strip | full |
| LLR-5715.1/1 | `parse[...].owner` `maria` | L::test_tc_6358_the_owner_and_sin_responsable | full |
| LLR-5715.1/2 | `echo.unknown_owner` | L::test_tc_6358_the_owner_and_sin_responsable; A::test_at_5715_owner_stakeholders_and_the_default_follow_up | full |
| LLR-5715.1/3 | `echo.ambiguous_owner` | L::test_tc_6358_the_owner_and_sin_responsable; A::test_at_5715_owner_stakeholders_and_the_default_follow_up | full |
| LLR-5715.1/4 | `echo.many_owners` | L::test_tc_6358_the_owner_and_sin_responsable; A::test_at_5715_owner_stakeholders_and_the_default_follow_up | full |
| LLR-5715.1/5 | `echo.roadblock_no_owner_default`, `plans.roadblock_no_owner`, `stored.with_no_owner` | L::test_tc_6358_the_owner_and_sin_responsable; A::test_at_5715_owner_stakeholders_and_the_default_follow_up | full |
| LLR-5715.1/6 | `outcomes.roadblock_no_owner` (` · sin responsable`) | A::test_at_5715_owner_stakeholders_and_the_default_follow_up | full |
| LLR-5715.2/1 | `parse[...].stakeholders` `["jlopez"]` | L::test_tc_6359_stakeholders_resolved_deduplicated_and_capped | full |
| LLR-5715.2/2 | `echo.unknown_stake` | L::test_tc_6359_stakeholders_resolved_deduplicated_and_capped; A::test_at_5715_owner_stakeholders_and_the_default_follow_up | full |
| LLR-5715.2/3 | `echo.ambiguous_stake` | L::test_tc_6359_stakeholders_resolved_deduplicated_and_capped; A::test_at_5715_owner_stakeholders_and_the_default_follow_up | full |
| LLR-5715.2/4 | `+laura +laura` → one `laura` (plan and stored) | L::test_tc_6359_stakeholders_resolved_deduplicated_and_capped; A::test_at_5715_owner_stakeholders_and_the_default_follow_up | full |
| LLR-5715.2/5 | `constants.stakeholders_max` accepted, one more → `messages.stake_many` | L::test_tc_6359_stakeholders_resolved_deduplicated_and_capped; A::test_at_5715_too_many_stakeholders_are_refused | full |
| LLR-5715.3/1 | `default_follow.from_today`, `.from_today_label` | L::test_tc_6360_the_default_follow_up_is_two_working_days | full |
| LLR-5715.3/2 | `default_follow.from_friday`, `.from_saturday`, `.from_sunday` | L::test_tc_6360_the_default_follow_up_is_two_working_days | full |
| LLR-5715.3/3 | `default_follow.with_holiday_monday`, `.with_holiday_label`, `echo.roadblock_default_with_holiday` | L::test_tc_6360_the_default_follow_up_is_two_working_days; A::test_at_5715_a_holiday_moves_the_default_follow_up | full |
| LLR-5715.3/4 | `default_follow.board_calendar_from_today` | L::test_tc_6360_the_default_follow_up_is_two_working_days | partial (shipped `add_workdays`/`project_calendar`) |
| LLR-5715.3/5 | `echo.roadblock_owner_mail` (no default clause), `plans.roadblock_owner` | L::test_tc_6360_the_default_follow_up_is_two_working_days | full |
| LLR-5715.3/6 | `labels.*`, `day_label.*`, `today_label` | L::test_tc_6360_tc_6368_day_and_month_labels | full |
| LLR-5716.1/1 | `plans.followup`, `echo.followup_next` | L::test_tc_6361_a_note_on_a_selected_roadblock_is_its_follow_up | full |
| LLR-5716.1/2 | `plans.followup_no_next`, `echo.followup_no_next` | L::test_tc_6361_a_note_on_a_selected_roadblock_is_its_follow_up | full |
| LLR-5716.1/3 | `echo.followup_followed` (no clears clause) | L::test_tc_6361_a_note_on_a_selected_roadblock_is_its_follow_up; A::test_tc_6361_a_followed_roadblock_shows_no_clears_clause | full |
| LLR-5716.1/4 | after `plans.followup`: `e4` next `2026-12-18`, silent null | A::test_tc_6361_a_follow_up_commit_on_e4[followup] | full |
| LLR-5716.1/5 | after `plans.followup_no_next`: `e4` keeps `open_roadblocks.e4.next`, silent null | A::test_tc_6361_a_follow_up_commit_on_e4[followup_no_next] | full |
| LLR-5716.2/1 | `echo.resolve_stays_blocked`, `plans.resolved` | L::test_tc_6362_r_resolves_the_selected_roadblock; A::test_tc_6362_resolving_e6_leaves_s3_blocked_by_e4 | full |
| LLR-5716.2/2 | `echo.resolve_blank_stays_blocked`, `plans.resolved_blank` | L::test_tc_6362_r_resolves_the_selected_roadblock | full |
| LLR-5716.2/3 | `echo.resolve_back_on_track`, `.resolve_back_on_track_no_stage` | L::test_tc_6362_r_resolves_the_selected_roadblock; A::test_tc_6362_a_lone_roadblock_goes_back_on_track | full |
| LLR-5716.2/4 | `echo.resolve_with_stake` | L::test_tc_6362_r_resolves_the_selected_roadblock | full |
| LLR-5716.2/5 | after commit on `e6`: open list only `e4`, `s3` still blocked | A::test_tc_6362_resolving_e6_leaves_s3_blocked_by_e4 | full |
| LLR-5716.3/1 | `echo.resolve_no_roadblock` (stage `s3`) | L::test_tc_6363_r_without_a_selected_open_roadblock_is_refused; A::test_tc_6363_r_without_a_selected_open_roadblock_writes_nothing[resolve_no_roadblock] | full |
| LLR-5716.3/2 | `echo.resolve_no_roadblock_e3` — premise (`e3` selected) at layer 0; the pilot on `e3`'s stage row `s2` (E4 ruling) | L::test_tc_6363_...; A::test_tc_6363_...[resolve_no_roadblock_e3] | full |
| LLR-5716.3/3 | `echo.resolve_no_roadblock_e5` — premise (`e5` selected) at layer 0; the pilot on `e5`'s stage row `s2` (E4 ruling) | L::test_tc_6363_...; A::test_tc_6363_...[resolve_no_roadblock_e5] | full |
| LLR-5716.3/4 | `echo.resolve_no_roadblock_none_single` | L::test_tc_6363_...; A::test_tc_6363_...[resolve_no_roadblock_none_single] | full |
| LLR-5716.3/5 | `echo.resolve_none_multi` (`messages.no_target`) | L::test_tc_6363_...; A::test_tc_6363_...[resolve_none_multi] | full |
| LLR-5716.4/1 | `ghost.target_e6` | L::test_tc_6379_a_roadblock_on_a_deleted_stage_can_still_be_followed_and_resolved | full |
| LLR-5716.4/2 | `ghost.followup_echo`, `.followup_plan_stage`, `.followup_plan_parent` | L::test_tc_6379_...; A::test_tc_6379_a_stage_deleted_in_the_form_keeps_its_roadblocks_workable | full |
| LLR-5716.4/3 | `ghost.resolve_echo`, `.resolve_plan_stage`, `.resolve_plan_parent` | L::test_tc_6379_...; A::test_tc_6379_... | full |
| LLR-5716.4/4 | committed resolution takes `e6` off the open list | A::test_tc_6379_a_stage_deleted_in_the_form_keeps_its_roadblocks_workable | full |
| LLR-5716.4/5 | `ghost.roadblock_refused` | L::test_tc_6379_...; A::test_tc_6379_... | full |
| LLR-5716.4/6 | `ghost.note_on_task_entry_refused` | L::test_tc_6379_a_roadblock_on_a_deleted_stage_can_still_be_followed_and_resolved | full |
| LLR-5717.1/1 | `targets.project` | L::test_tc_6364_the_target_follows_the_selection | full |
| LLR-5717.1/2 | `targets.stage_s2` | L::test_tc_6364_the_target_follows_the_selection | full |
| LLR-5717.1/3 | `targets.entry_e5` — premise at layer 0; the pilot lands from `e5`'s stage row `s2` (E4 ruling) | L::test_tc_6364_the_target_follows_the_selection; A::test_tc_6364_tc_6366_a_note_lands_on_the_selected_entrys_stage | full |
| LLR-5717.1/4 | `targets.entry_e4` | L::test_tc_6364_the_target_follows_the_selection | full |
| LLR-5717.1/5 | `targets.task_t_sso` | L::test_tc_6364_the_target_follows_the_selection | full |
| LLR-5717.1/6 | `targets.unknown_stage` | L::test_tc_6364_the_target_follows_the_selection | full |
| LLR-5717.1/7 | `targets.none` | L::test_tc_6364_the_target_follows_the_selection | full |
| LLR-5717.1/8 | `current_stage` (six days; no stages → none) | L::test_tc_6364_the_target_follows_the_selection | full |
| LLR-5717.2/1 | `targets.none`, `echo.no_target` | L::test_tc_6365_no_target_refuses_and_writes_nothing; A::test_tc_6365_no_target_writes_nothing[none] | full |
| LLR-5717.2/2 | `targets.unknown_stage` — premise (stage `nope`) at layer 0; the pilot on the drawn `t-ghost` task row, its stage `s9` an unknown stage id (E4 ruling) | L::test_tc_6364_...; L::test_tc_6365_...; A::test_tc_6365_...[unknown_stage] | full |
| LLR-5717.2/3 | `targets.task_no_stage` | L::test_tc_6365_...; A::test_tc_6365_...[task_no_stage] | full |
| LLR-5717.2/4 | `targets.task_ghost_stage` | L::test_tc_6365_...; A::test_tc_6365_...[task_ghost_stage] | full |
| LLR-5717.2/5 | `targets.foreign_entry` | L::test_tc_6365_...; A::test_tc_6365_...[foreign_entry] | full |
| LLR-5717.2/6 | board file unchanged, strip open | L::test_tc_6365_...; A::test_tc_6365_no_target_writes_nothing | full |
| LLR-5717.3/1 | `plans.note_s2` stored | A::test_tc_6364_tc_6366_a_note_lands_on_the_selected_entrys_stage | full |
| LLR-5717.3/2 | two commits → distinct non-empty ids | A::test_tc_6364_tc_6366_a_note_lands_on_the_selected_entrys_stage | full |
| LLR-5717.3/3 | `constants.entry_keys` order in the file | A::test_tc_6364_tc_6366_...; A::test_tc_6341_a_roadblock_commit_writes_one_ten_key_object | full |
| LLR-5717.3/4 | `plans.note_s2` as the pure plan (`EntryPlan`) | L::test_tc_6366_a_note_plan_lands_on_the_selected_entrys_stage | partial (the plan, before the commit) |
| LLR-5717.4/1 | `plans.task_fields` (stage FIELD, no `extra["stage"]`, `created`) | A::test_tc_6367_a_task_line_creates_one_task_in_the_stage | full |
| LLR-5717.4/2 | `plans.task_stage.before_save` (read at `Board.add_task`) | A::test_tc_6367_a_task_line_creates_one_task_in_the_stage | full |
| LLR-5717.4/3 | `plans.task_stage.after_reload` | A::test_tc_6367_a_task_line_creates_one_task_in_the_stage | full |
| LLR-5717.4/4 | `stored.task` but ids, `task_id == task.id`; file `"stage"`, `created` | A::test_tc_6367_a_task_line_creates_one_task_in_the_stage | full |
| LLR-5717.4/5 | `plans.task` as the pure plan | L::test_tc_6367_a_task_plan_carries_its_due_and_stage | partial (the plan, before the commit) |
| LLR-5717.5/1 | `echo.roadblock_owner_mail` | L::test_tc_6368_the_exact_echoes; A::test_at_5715_owner_stakeholders_and_the_default_follow_up | full |
| LLR-5717.5/2 | `echo.roadblock_no_owner_default` | L::test_tc_6368_the_exact_echoes | full |
| LLR-5717.5/3 | `echo.note` | L::test_tc_6368_the_exact_echoes; A::test_tc_6368_task_without_a_date_word | full |
| LLR-5717.5/4 | `echo.note_no_email_stakeholder` | L::test_tc_6368_the_exact_echoes | full |
| LLR-5717.5/5 | `echo.task_with_due` | L::test_tc_6368_the_exact_echoes; A::test_tc_6367_a_task_line_creates_one_task_in_the_stage | full |
| LLR-5717.5/6 | `echo.task_no_due` | L::test_tc_6368_the_exact_echoes; A::test_tc_6368_task_without_a_date_word | full |
| LLR-5717.6/1 | `commit_hostile.not_a_list` | A::test_tc_6377_committing_onto_a_hostile_stored_value[not_a_list] | full |
| LLR-5717.6/2 | `commit_hostile.non_dict_items`, `.non_dict_items_stored_len` | A::test_tc_6377_committing_onto_a_hostile_stored_value[non_dict_items] | full |
| LLR-5717.7/1 | `commit_hostile.at_max_echo`, `messages.entries_full` | L::test_tc_6378_a_full_log_refuses_the_line; A::test_tc_6378_a_full_log_refuses_and_writes_nothing | full |
| LLR-5717.7/2 | bytes, entries, undo stack unchanged; strip open | A::test_tc_6378_a_full_log_refuses_and_writes_nothing | full |
| LLR-5717.7/3 | one item fewer accepts the line | L::test_tc_6378_a_full_log_refuses_the_line | full |
| LLR-5717.7/4 | `commit_hostile.over_max_echo` (1,001 items, R-E5-3; was LLR-5717.6/2's replacement) | L::test_tc_6378_an_over_cap_log_refuses_the_line_too; A::test_tc_6378_an_over_cap_log_refuses_and_keeps_every_item | full |
| LLR-5717.7/5 | 1,001 items: bytes, the 1,001 stored items, undo stack unchanged; strip open | A::test_tc_6378_an_over_cap_log_refuses_and_keeps_every_item | full |
| LLR-5717.8/1 | the landing through `E`: `stage_sel` on `e5`'s drawn twin, the `s2` stage row (`selection.stage_sel_stage_s2`, the same target stage as `selection.stage_sel_entry_e5`), wins over the focused `p-portal`; the `e5` premise itself is /2 (E4 ruling) | A::test_tc_6364_tc_6366_a_note_lands_on_the_selected_entrys_stage | full |
| LLR-5717.8/2 | `selection.stage_sel_entry_e5` | A::test_tc_6380_the_selection_comes_from_stage_sel_then_task_then_project | partial (`_entry_selection` called directly) |
| LLR-5717.8/3 | `selection.stage_sel_stage_s2` | A::test_tc_6380_... | partial (direct call) |
| LLR-5717.8/4 | `selection.stage_sel_task_t_sso` | A::test_tc_6380_... | partial (direct call) |
| LLR-5717.8/5 | `selection.foreign_entry_then_task` | A::test_tc_6380_... | partial (direct call) |
| LLR-5717.8/6 | `selection.stale_stage_then_project` | A::test_tc_6380_... | partial (direct call) |
| LLR-5717.8/7 | `selection.nothing`; no `selected_entry_id`/`selected_stage_id` | A::test_tc_6380_... | partial (direct call) |
| LLR-5719.1/1 | `stored.note` in the file on `s3` at TODAY; strip closed; view refreshed; undo +1; `Board.save` once | A::test_tc_6372_one_commit_one_save_one_undo_record | full |
| LLR-5719.1/2 | `t:` — `Board.save` once inside `add_task`; saved `task_id` is the saved task's id | A::test_tc_6372_one_commit_one_save_one_undo_record | full |
| LLR-5719.1/3 | a refused line: bytes, undo stack unchanged, no save, strip open | A::test_tc_6372_one_commit_one_save_one_undo_record | full |
| LLR-5719.2/1 | `outcomes.roadblock_owner`, `outcomes.status_line.roadblock_owner` | A::test_tc_6373_tc_6374_every_kind_outcome_then_its_undo | full |
| LLR-5719.2/2 | `outcomes.roadblock_no_owner` | A::test_tc_6373_tc_6374_every_kind_outcome_then_its_undo | full |
| LLR-5719.2/3 | `outcomes.note` — premise (`e5` selected) at layer 0 through `strip.entry_outcome`; the pilot commits from `e5`'s stage row `s2` (E4 ruling) | L::test_tc_6373_the_note_outcome_on_the_selected_note_e5; A::test_tc_6373_tc_6374_every_kind_outcome_then_its_undo | full |
| LLR-5719.2/4 | `outcomes.followup_next` | A::test_tc_6373_tc_6374_every_kind_outcome_then_its_undo | full |
| LLR-5719.2/5 | `outcomes.followup_no_next` | A::test_tc_6373_tc_6374_every_kind_outcome_then_its_undo | full |
| LLR-5719.2/6 | `outcomes.resolved` | A::test_tc_6373_tc_6374_every_kind_outcome_then_its_undo | full |
| LLR-5719.2/7 | `outcomes.task`, `outcomes.status_line.task` | A::test_tc_6373_tc_6374_every_kind_outcome_then_its_undo | full |
| LLR-5719.2/8 | no toast for any outcome | A::test_tc_6373_tc_6374_every_kind_outcome_then_its_undo | full |
| LLR-5719.3/1 | `u` after each kind removes only that entry (and task), one save | A::test_tc_6373_tc_6374_every_kind_outcome_then_its_undo | full |
| LLR-5719.3/2 | resolved `e6` open again; `e4` next/silence back | A::test_tc_6373_tc_6374_every_kind_outcome_then_its_undo | full |
| LLR-5719.3/3 | `undo.roadblock`, `undo.resolved`, `undo.task` (no suffix) | A::test_tc_6373_tc_6374_every_kind_outcome_then_its_undo | full |
| LLR-5719.3/4 | `undo.stage_gone` | A::test_tc_6374_undo_after_the_stage_was_deleted[note] | partial (stage removed with `models.apply_project_stages` in memory, not the form) |
| LLR-5719.3/5 | `undo.task_stage_gone` | A::test_tc_6374_undo_after_the_stage_was_deleted[task] | partial (as /4) |
| LLR-5719.3/6 | commit + undo on an entry-less project restore the bytes | A::test_tc_6374_commit_and_undo_restore_the_bytes | full |
| LLR-5719.3/7 | a record whose entry was removed by hand: skipped, the next record undone | A::test_tc_6374_stale_records_are_skipped_without_a_write | full |
| LLR-5719.3/8 | a record whose stored value became `7`: skipped, no write, no raise | A::test_tc_6374_stale_records_are_skipped_without_a_write | full |
| LLR-5719.3/9 | stored `[]`: commit + `u` keep `[]` and the bytes (R-E5-3) | A::test_tc_6374_undo_restores_the_exact_stored_value[empty_list] | full |
| LLR-5719.3/10 | stored `7`: commit replaces, `u` puts `7` back, bytes equal (R-E5-3) | A::test_tc_6374_undo_restores_the_exact_stored_value[not_a_list] | full |
| LLR-5719.4/1 | note commit with `PermissionError`: memory, stack, file unchanged; strip open; one warning | A::test_tc_6375_a_failed_save_on_commit_rolls_back[note] | full |
| LLR-5719.4/2 | `t:` commit with `PermissionError`: as /1, tasks unchanged | A::test_tc_6375_a_failed_save_on_commit_rolls_back[task] | full |
| LLR-5719.4/3 | after the failed `t:`: exactly one birth line in the history | A::test_tc_6375_a_failed_save_on_commit_rolls_back[task] | full |
| LLR-5719.5/1 | `u` after a note with `PermissionError`: entry kept, record re-pushed, one warning; second `u` removes | A::test_tc_6376_a_failed_save_on_undo_restores_and_repushes[note] | full |
| LLR-5719.5/2 | `u` after a `t:` with `PermissionError`: entry and task kept; second `u` removes both | A::test_tc_6376_a_failed_save_on_undo_restores_and_repushes[task] | full |

## Amended canon case rows

Cases for the amended canon ids that §9 of the requirement file names (trace_check CASE rows),
each mapped to the incG2 test that verifies the amendment. Added at E4 integration.

| Case | Example id | Test name | Full or partial |
|---|---|---|---|
| HLR-5651/1 | `KEYMAP` gains the `E` row (`key_token`) | L::test_tc_6348_the_e_row_in_keymap; A::test_tc_6348_the_key_bar_shows_E_Entry | full |
| HLR-5652/1 | `E` opens one `entry` strip; one strip at a time with `d`/`a` | A::test_tc_6349_E_opens_one_docked_entry_strip | full |
| HLR-5657/1 | `clean.*` through the entry kind | A::test_tc_6352_pasted_and_long_lines_are_cleaned | full |
| HLR-5659/1 | `esc`/`enter`/`ctrl+m`/`tab`/`shift+tab` on the entry strip | A::test_tc_6351_esc_closes_enter_and_ctrl_m_commit_tab_stays | full |
| HLR-5661/1 | `a` typed into the mounted entry strip runs no `add_task` | A::test_tc_6353_terminal_key_names_type_text_and_run_no_seat_action | full |
| HLR-5672/1 | `outcomes.*` on the status line with ` · u undo`, no toast | A::test_tc_6373_tc_6374_every_kind_outcome_then_its_undo | full |
| HLR-5675/1 | `echo_cut.cut_194`, `echo_cut.cut_80`; `[bold]` painted literally | A::test_tc_6350_a_long_echo_is_cut_with_an_ellipsis; A::test_tc_6350_echo_and_hint_rows_at_196 | full |
| HLR-5678/1 | `undo.*` confirmations with no suffix | A::test_tc_6373_tc_6374_every_kind_outcome_then_its_undo | full |
| LLR-4301.2/1 | the `t:` task carries a `created` stamp | A::test_tc_6367_a_task_line_creates_one_task_in_the_stage | full |
| LLR-5674.1/1 | a refusal is painted in place, the strip stays open, nothing written | A::test_tc_6363_r_without_a_selected_open_roadblock_writes_nothing | full |
| LLR-5674.1/2 | a failed save warns once (`notify`, markup off) | A::test_tc_6375_a_failed_save_on_commit_rolls_back | full |

## Gaps left open

- G-1 (LLR-5713.6/3): Windows Terminal delivery cannot be shown under pytest; the §8 source
  record stands, the pilot uses Textual's key names. A manual check on Windows Terminal is the
  only full evidence.
- G-2 (E3-G2-16): `E` in the `setup` view is undecided (refuse, or open with the resolved
  target); no requirement, no test.
- G-3 (E3-G2-17): per-kind token grammar (`t: … next <day>`, `r: … @owner`) undecided; no test.
- G-4 (E3-G2-14, incG3's): `stage_sel` reset on `switch_board`; not incG2's; no test.
- G-5 (E3-G2-12): `echo.roadblock_default_with_holiday` is assembled by an f-string in the
  examples script, not by its `echo_entry`; the tests compare the product to it as written.
- G-6 (E3-G2-15): the graph names `_on_entry_cancelled`; the tests assert the behaviour only
  (`esc` closes unchanged), not the callback name.
- G-7 (R-E3-7): `E` on another board's row in a lens places nothing "for now"; no requirement,
  no test.
- G-8: adding the `E` row changes key-bar/`KEYMAP` snapshots outside this increment's files.
  §9 names only `tests/test_status_line.py` (its data lives in incS3's `examples.json`
  `keybar`/`bindings`, to be regenerated on the implemented tree). Not named by §9 and
  expected to fail too: the law guard `tests/test_colour_budget_app.py` (TC-203,
  `KEYBAR_BASE`), `tests/test_quick_add.py` TC-6175 (`len(KEYMAP) == 70` and its key-bar
  snapshots), and possibly `tests/test_project_order_app.py:1170`. Left unchanged (the brief
  allows changes only where §9 or a ruling names them); a conductor ruling is needed.
- G-9 (E3-G2-20): the README key-table row for `E` (the key-seat law's README test) is the
  implementation pass's.
- G-10 (E3-G2-10): LLR-5712.1/5 encodes "latest follow-up = latest `at`, ties by stored order",
  which the requirement text does not pin yet and the examples' mirror does not do (it takes the
  last stored); the conductor should confirm it.
- G-11: "no selection" in the running app exists only on a board with no visible task
  (`_select_first`); the pilot no-selection cases use such boards. Worth recording for incG3,
  whose `stage_sel` is the real selection in the stage gantt.
