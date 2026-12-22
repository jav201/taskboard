# Test cases — inc10B (batch 2026-12-21-batch-01)

Requirements: `inc10B/01-requirements.md` (they win). Examples: `inc10B/examples/examples.json`
(computed by `inc10B/examples/compute_examples.py`; every expected value is read from it).

Test file: `B` = `tests/test_batch10_inc10b.py` (unit + composed-frame + real-app checks for
`US-6003` and `US-6004`).

| case | example id | test | full / partial |
|---|---|---|---|
| HLR-6010/1 | `open_age.e4_g3, open_age.e6_g3, open_age.o_e2_g3` | B::test_at_6010_open_roadblocks_age_working_days_all_widths | full |
| HLR-6011/1 | `resolve_echo.*` | B::test_at_6011_strip_resolve_echo_working_days_in_app | full |
| HLR-6012/1 | `retro.q4_facts, retro.q4_rows, retro.weekend_slip, retro.thread_pick` | B::test_at_6012_retro_and_thread_working_days | full |
| HLR-6013/1 | `flow.shipped_fixture, flow.divergence, flow.edges` | B::test_at_6013_flow_view_working_days_and_calendar_heatmap | full |
| HLR-6014/1 | `lens_calendar.*, internals.origin_fields` | B::test_at_6014_lens_per_origin_calendar_across_surfaces | full |
| HLR-6015/1 | `internals.*` | B::test_at_6015_lean_lens_log_next_default_cal_and_views_cleanups | full |
| LLR-6010.1/1 | `open_age.e4_g3, open_age.e6_g3, open_age.o_e2_g3, open_age.across_custom_holiday` | B::test_tc_7600_open_roadblocks_since_wd_and_column_widths | full |
| LLR-6010.2/1 | `open_age.future_clamped, open_age.weekend_only` | B::test_tc_7601_open_roadblocks_future_and_unparsable_opened | full |
| LLR-6011.1/1 | `resolve_echo.e6_g2_default, resolve_echo.e4_across_weekend, resolve_echo.with_holiday` | B::test_tc_7602_strip_resolve_echo_wd_and_holidays | full |
| LLR-6011.2/1 | `resolve_echo.future_opened` | B::test_tc_7603_strip_resolve_future_and_unparsable_at | full |
| LLR-6012.1/1 | `retro.q4_facts` | B::test_tc_7604_retro_facts_roadblocks_wd | full |
| LLR-6012.2/1 | `retro.q4_facts, retro.weekend_slip` | B::test_tc_7605_retro_facts_stage_slip_wd_and_zero_wd_omitted | full |
| LLR-6012.3/1 | `retro.q4_rows, retro.thread_pick` | B::test_tc_7606_retro_rows_held_wd_and_thread_longest_held | full |
| LLR-6013.1/1 | `flow.shipped_fixture, flow.divergence` | B::test_tc_7607_flow_cycle_times_wd_and_integer_median | full |
| LLR-6013.2/1 | `flow.edges` | B::test_tc_7608_flow_heatmap_calendar_unchanged_and_legend_3wd | full |
| LLR-6013.3/1 | `flow.edges` | B::test_tc_7609_flow_negative_weekend_and_edge_date_intervals | full |
| LLR-6014.1/1 | `lens_calendar.*, internals.origin_fields` | B::test_tc_7610_lens_calendar_for_and_origin_fields | full |
| LLR-6014.2/1 | `lens_calendar.*` | B::test_tc_7611_lens_per_origin_calendar_stage_present_deck | full |
| LLR-6015.1/1 | — (`history.snapshot` spy) | B::test_tc_7612_lens_compose_and_raw_read_skip_baseline | full |
| LLR-6015.2/1 | — (`open_board` log spy) | B::test_tc_7613_lens_log_next_delegates_to_open_board | full |
| LLR-6015.3/1 | `internals.*` | B::test_tc_7614_default_calendar_milestone_suffix_and_ctx_cal_removed | full |

Rows: 21 (6 HLR, 15 LLR) covering all 21 active requirements of `inc10B/01-requirements.md`.
