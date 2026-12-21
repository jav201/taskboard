# Test cases — incR3b, the H section and the «Closed projects» table (batch 2026-12-18-batch-02)

Requirements: `incR3b/01-requirements.md` (they win). Examples: `incR3b/examples/examples.json`
(every expected value is read from it or computed in the test from R2's real compilation through
R3a's exported names; none is retyped). Format: `roles/tester.md` — one row per alternative of a
requirement: `<requirement id>/<n> | example id | test name | full or partial`.

Test files (all new; R3b's by the split R-E1-B9-7 — R3a's V, U and F are in
`incR3a/02-test-cases-R3a.md`; R3b imports R3a's F, `tests/postmortem_fixture.py`):

| key | file | layer |
|---|---|---|
| H | `tests/test_postmortem_report.py` | `report_html.extract` on R2's fixture written to `tmp_path` (its history written by R1's writer, R-E3-B9-11) and on R3a's hostile board; the written workspace file parsed with `html.parser` (R-E3-B9-21); the deck's bytes; the timed extractions; TC-7460, the integration with R3a's `H` on the postmortem |
| P | `tests/test_postmortem_report_page.py` | the written workspace page in headless Chromium (`tests/report_browser.py`, as `tests/test_report_workspace.py`): the chip, the section, the closed rows under the project filter, print, «Download this view», the shell law, the hostile page; `require_browser()` skips unless `TASKBOARD_REQUIRE_BROWSER` is set (CI) — Playwright is not installed on this machine, so these nodes skip here and run on the CI |

Shipped tests re-baselined by name (R-E1-R3-6; a comment naming the ruling at each):
`tests/test_report_html.py` TC-3101 (`TOP_KEYS` gains `postmortem`);
`tests/test_report_workspace.py` `test_the_page_shell_holds_no_board_text` is extended by TC-7486,
not changed. `tests/test_lens_app.py:1513` and `:2151` (spies with `extract`'s signature) change
only if a caller passes `postmortem=` (A-R3b-1).

RED on base: the extraction has no key (TC-7469); a node that needs R3a's
`taskboard.postmortem_view` fails at its `need()` seam until R3a lands (R3a, then R3b,
R-E3-B9-17), so its real RED control is its mutant (the requirement's *NC*), which E4 runs on the
implementation. TC-7460 needs both R3a's `H` and R3b's part: it is RED until R3b lands on top of
R3a. Timing nodes use `tests/plan_fixture.timed` / `assert_within` and run on windows-latest too;
their TIMING lines are read on the Windows CI at E4 (E3-R3-18).

Full / partial (card rule 3): *full* = the product produces what the test asserts through the
route the requirement names (the written file, the page in Chromium); a P node that skips for want
of a browser is reported as skipped, never as passed.

## Cases

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-5984/1 | AT-5984 | H::test_at_5984_extract_carries_the_part | full |
| LLR-5984.1/1 | report fixture → postmortem None; top_keys_added | H::test_tc_7469_key_always_present | full |
| LLR-5984.2/1 | html.p-acme.h2; tc_7460.html_starts | H::test_tc_7470_project_part_acme | full |
| LLR-5984.2/2 | html.p-initech.h2 | H::test_tc_7470_project_part_initech | full |
| LLR-5984.2/3 | tc_7460.file: `H` on Acme's postmortem → the data's project part | H::test_tc_7460_h_on_the_postmortem_writes_the_section | full |
| LLR-5984.3/1 | stageless project | H::test_tc_7471_stageless_project_none | full |
| LLR-5984.3/2 | inbox key | H::test_tc_7471_inbox_none | full |
| LLR-5984.4/1 | closed_projects[*].project | H::test_tc_7472_closed_rows_keys_and_order | full |
| LLR-5984.4/2 | variants.stageless_completed_rows (no row) | H::test_tc_7472_stageless_closed_project_has_no_row | full |
| LLR-5984.4/3 | no closed project → None | H::test_tc_7472_no_closed_project_none | full |
| LLR-5984.4/4 | archived completed project | H::test_tc_7472_archived_closed_project_has_a_row | full |
| LLR-5984.5/1 | 2 reads, 3 compiles | H::test_tc_7473_one_read_per_board | full |
| LLR-5984.5/2 | today passed through | H::test_tc_7473_today_passed | full |
| LLR-5984.5/3 | 0 writes | H::test_tc_7473_no_write | full |
| LLR-5984.6/1 | compile raising for p-app → copy_examples.refuse_failed_value in its row | H::test_tc_7474_raising_compile_row | full |
| LLR-5984.6/2 | row builder raising for p-app → the other rows whole | H::test_tc_7474_raising_row_builder | full |
| LLR-5984.6/3 | section builder raising → the paragraph | H::test_tc_7474_raising_section_builder | full |
| LLR-5984.7/1 | all scope, postmortem=False → None, 0 reads | H::test_tc_7493_no_part_no_read_all | full |
| LLR-5984.7/2 | project scope, postmortem=False → None, 0 reads | H::test_tc_7493_no_part_no_read_project | full |
| LLR-5984.7/3 | the default keeps the parts | H::test_tc_7493_default_builds_the_part | full |
| LLR-5984.7/4 | `H`, `c` (the deck only): `extract` called with `postmortem=False`; the deck written (R-E3-B9-22, `app.py` `_on_report_chosen`) | H::test_tc_7493_call_site_h_deck_only | full |
| LLR-5984.7/5 | `H`, `b` (the workspace): the call keeps the part; the file holds the three closed rows `CLOSED_KEYS` | H::test_tc_7493_call_site_h_workspace | full |
| LLR-5984.7/6 | `H`, `a` (both): the part kept for the workspace | H::test_tc_7493_call_site_h_both | full |
| LLR-5984.7/7 | the presentation's `x` (`PresentScreen.action_export`): the deck only, `postmortem=False` | H::test_tc_7493_call_site_present_x | full |
| LLR-5984.7/8 | `taskboard --report --report-kind deck` (`__main__.run_report`): `postmortem=False` | H::test_tc_7493_call_site_cli_deck | full |
| LLR-5984.7/9 | `taskboard --report --report-kind workspace` and `both`: the part kept, the closed rows by project in order (lane key `#0`) | H::test_tc_7493_call_site_cli_workspace | full |
| HLR-5985/1 | AT-5985 | H::test_at_5985_the_section_html | full |
| LLR-5985.1/1 | html.p-acme.h2 / sub | H::test_tc_7475_heading_closed | full |
| LLR-5985.1/2 | html.p-initech.h2 | H::test_tc_7475_heading_open | full |
| LLR-5985.1/3 | html.p-app.h2 (last activity) | H::test_tc_7475_heading_last_activity | full |
| LLR-5985.1/4 | variants.basis_today_h2 | H::test_tc_7475_heading_closing_day_unknown | full |
| LLR-5985.2/1 | html.p-acme.tiles | H::test_tc_7476_tiles_acme | full |
| LLR-5985.2/2 | html.p-initech.tiles | H::test_tc_7476_tiles_initech | full |
| LLR-5985.2/3 | html.p-app.tiles | H::test_tc_7476_tiles_app | full |
| LLR-5985.2/4 | variants.unstarted_initech_tiles; unstarted_holds_none | H::test_tc_7476_not_started_tile_holds_no_none | full |
| LLR-5985.3/1 | html.p-acme.chart (5 stage rows) | H::test_tc_7477_chart_stage_rows | full |
| LLR-5985.3/2 | html.p-acme.chart (4 roadblock rows; size_end) | H::test_tc_7477_chart_roadblock_rows_and_size_end | full |
| LLR-5985.3/3 | hostile.chart_roadblock_rows (50) | H::test_tc_7477_chart_cut_at_50 | full |
| LLR-5985.4/1 | html.p-acme.stage_rows | H::test_tc_7478_table_stage_rows | full |
| LLR-5985.4/2 | html.p-acme.rb_rows | H::test_tc_7478_table_rb_rows | full |
| LLR-5985.4/3 | html.p-acme.slip_rows | H::test_tc_7478_table_slip_rows | full |
| LLR-5985.4/4 | html.p-acme.added_rows | H::test_tc_7478_table_added_rows | full |
| LLR-5985.4/5 | hostile 1,000 table rows | H::test_tc_7478_tables_hold_every_row | full |
| LLR-5985.4/6 | E5-B9-6: the phase bars on R3a's rule; the first phase renamed `Pendiente` (board and history lines) | H::test_tc_7478_phase_bars_find_the_first_phase_by_position | full |
| LLR-5985.5/1 | App móvil pm-missing | H::test_tc_7479_missing_note_app | full |
| LLR-5985.5/2 | Acme pm-missing | H::test_tc_7479_missing_note_acme | full |
| LLR-5985.6/1 | hostile.constant_tags ⊇ the parsed tags of the written file | H::test_tc_7480_constant_tags | full |
| LLR-5985.6/2 | no on* attribute, no comment in the parse | H::test_tc_7480_no_event_attribute_no_comment | full |
| LLR-5985.6/3 | no href/src | H::test_tc_7480_no_link_or_resource | full |
| LLR-5985.6/4 | hostile.fields as text; hostile.escaped in the source | H::test_tc_7480_hostile_payloads_are_text | full |
| LLR-5985.6/5 | the data element holds no raw `<` `>` `&` | H::test_tc_7480_data_element_is_script_safe | full |
| LLR-5985.7/1 | E5-B9-10: a lone surrogate in an Acme task note; a same-day file kept byte-equal | H::test_tc_e5_b9_10_a_lone_surrogate_writes_no_file | full |
| LLR-5985.8/1 | E5-B9-10: `taskboard --report "Portal Acme"` on that board | H::test_tc_e5_b9_10_cli_exits_1_and_writes_nothing | full |
| LLR-5985.6/6 | Chromium: window_x undefined, dialogs 0, no img/script/on* in #s-postmortem (project, all, downloaded) | P::test_tc_7480_hostile_pages_in_a_browser | full |
| HLR-5986/1 | AT-5986 | H::test_at_5986_closed_rows | full |
| LLR-5986.1/1 | closed_projects[0] | H::test_tc_7481_closed_row_0 | full |
| LLR-5986.1/2 | closed_projects[1] | H::test_tc_7481_closed_row_1 | full |
| LLR-5986.1/3 | closed_projects[2] (last activity Sep 7) | H::test_tc_7481_closed_row_2 | full |
| LLR-5986.1/4 | variants.basis_today_closed_cell | H::test_tc_7481_closed_cell_unknown | full |
| LLR-5986.2/1 | closed_projects order | H::test_tc_7482_order_newest_first | full |
| LLR-5986.2/2 | same day, two boards → board order | H::test_tc_7482_ties_in_board_order | full |
| HLR-5987/1 | AT-5987 | P::test_at_5987_the_page_shows_the_part | full |
| LLR-5987.1/1 | Acme project report chip | P::test_tc_7483_chip_shown_and_toggles | full |
| LLR-5987.1/2 | hash carries postmortem | P::test_tc_7483_hash_carries_the_section | full |
| LLR-5987.1/3 | fixture report → no chip | P::test_tc_7483_no_chip_without_a_part | full |
| LLR-5987.2/1 | Acme report section text | P::test_tc_7484_project_section_shown | full |
| LLR-5987.2/2 | download.all_report_closed_rows.no_filter (Globex included) | P::test_tc_7484_closed_table_shown | full |
| LLR-5987.2/3 | download.all_report_closed_rows.project_filter_acme | P::test_tc_7484_closed_rows_follow_the_project_filter | full |
| LLR-5987.2/4 | download.all_report_closed_rows.status_done_only | P::test_tc_7484_status_filter_keeps_every_closed_row | full |
| LLR-5987.2/5 | printed rows | P::test_tc_7484_print_shows_the_same_rows | full |
| LLR-5987.3/1 | download.project_report_acme.no_filter → project | P::test_tc_7485_download_no_filter_keeps_the_part | full |
| LLR-5987.3/2 | download.project_report_acme.status_done_only → null, no Acme text | P::test_tc_7485_download_status_filter_drops_the_part | full |
| LLR-5987.3/3 | download.project_report_acme.search_api → null | P::test_tc_7485_download_search_drops_the_part | full |
| LLR-5987.3/4 | download.project_report_acme.search_keeps_all → null | P::test_tc_7485_download_any_search_drops_the_part | full |
| LLR-5987.3/5 | download.project_report_acme.notes_off → null | P::test_tc_7485_download_notes_off_drops_the_part | full |
| LLR-5987.3/6 | download.project_report_acme.postmortem_off → null | P::test_tc_7485_download_chip_off_drops_the_part | full |
| LLR-5987.3/7 | download.project_report_acme.an_archived_task_default_view → null | P::test_tc_7485_download_hidden_archived_task_drops_the_part | full |
| LLR-5987.3/8 | download.project_report_acme.project_filtered_out → null | P::test_tc_7485_download_drops_the_section | full |
| LLR-5987.3/9 | all report, no filter → three rows, Globex among the projects, same rows on reopening | P::test_tc_7485_download_keeps_every_closed_row | full |
| LLR-5987.3/10 | project filter on Acme → one closed row, AT-3103's absent | P::test_tc_7485_download_keeps_kept_closed_rows | full |
| LLR-5987.3/11 | project filter on Initech → null | P::test_tc_7485_download_no_closed_row_null | full |
| LLR-5987.4/1 | Acme report shell | P::test_tc_7486_shell_holds_no_board_text_project | full |
| LLR-5987.4/2 | all report shell | P::test_tc_7486_shell_holds_no_board_text_all | full |
| LLR-5987.5/1 | deck bytes equal | H::test_tc_7487_deck_ignores_the_part | full |
| HLR-5988/1 | AT-5988 | H::test_at_5988_the_cost_of_h | full |
| LLR-5988.1/1 | perf.h_project_seconds, Linux | H::test_tc_7488_project_extract_within_bound | full |
| LLR-5988.1/2 | perf.h_project_seconds, windows-latest | test_tc_7488_project_extract_within_bound (CI windows-latest) | full |
| LLR-5988.2/1 | perf.h_closed_seconds_per_project, Linux | H::test_tc_7489_closed_extract_within_bound | full |
| LLR-5988.2/2 | perf.h_closed_seconds_per_project, windows-latest | test_tc_7489_closed_extract_within_bound (CI windows-latest) | full |

## Counts

Case rows for 27 requirements (5 HLR, 22 LLR); every requirement has at least one row.
TC-7469..TC-7489, TC-7460 and TC-7493 are the LLRs' test ids, AT-5984..AT-5988 the HLRs'.

E5 fix pass (`00-e5-rulings.md`): +3 rows — LLR-5985.4/6 (E5-B9-6; LLR-5985.4's phase-bars clause
had no case, so the LLR was partial), LLR-5985.7/1 and LLR-5985.8/1 (E5-B9-10, the two new LLRs:
29 requirements, 24 LLR).

Batch end (the canon fold, R-E4-B9-14): +6 rows — LLR-5984.7/4–/9 above, the six call-site tests
of R-E3-B9-22 (`app.py` `_on_report_chosen` ×3, `PresentScreen.action_export`, `__main__.run_report`
×2); 89 case rows in all.
