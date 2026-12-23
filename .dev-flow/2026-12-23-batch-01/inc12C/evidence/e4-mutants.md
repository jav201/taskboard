# Mutant battery — inc12C (batch 2026-12-23-batch-01)

**Result: 12/12 killed, 0 survived.**

| Mutant | File | Killer test | Status | Summary |
|---|---|---|---|---|
| `M01-LLR-6220.1-subclass-bypass` | `plan.py` | `test_tc_8060_workday_table_matches_custom_calendar_and_subclass` | **KILLED** | `1 failed, 14 deselected in 0.25s` |
| `M02-LLR-6220.2-disable-table` | `plan.py` | `test_tc_8061_schedule_keystroke_zero_dates_calls_and_fast` | **KILLED** | `1 failed, 14 deselected in 0.35s` |
| `M03-LLR-6221.1-date-min-blocks` | `plan.py` | `test_tc_8062_blocks_and_schedule_handle_date_min_solo_slot` | **KILLED** | `1 failed, 14 deselected in 0.24s` |
| `M04-LLR-6221.2-window-min` | `plan.py` | `test_tc_8063_window_schedule_and_real_days_handle_date_min_max` | **KILLED** | `1 failed, 14 deselected in 0.25s` |
| `M05-LLR-6221.2-real-days-max` | `plan.py` | `test_tc_8063_window_schedule_and_real_days_handle_date_min_max` | **KILLED** | `1 failed, 14 deselected in 0.24s` |
| `M06-LLR-6222.1-disable-cache` | `plan_view.py` | `test_tc_8064_plan_view_cursor_moves_skip_axis_and_board_rows` | **KILLED** | `1 failed, 14 deselected in 1.61s` |
| `M07-LLR-6222.2-stale-cursor-bar` | `plan_view.py` | `test_tc_8065_plan_view_cached_frame_matches_uncached_plain_and_spans` | **KILLED** | `1 failed, 14 deselected in 1.51s` |
| `M08-LLR-6223.1-bars-wrap-css` | `plan_view.py` | `test_tc_8066_plan_view_clips_bars_at_40x12_and_60x16` | **KILLED** | `1 failed, 14 deselected in 1.08s` |
| `M09-LLR-6223.1-no-bars-crop` | `plan_view.py` | `test_tc_8066_plan_view_clips_bars_at_40x12_and_60x16` | **KILLED** | `1 failed, 14 deselected in 1.08s` |
| `M10-LLR-6224.1-disable-pm-cache` | `postmortem_view.py` | `test_tc_8068_postmortem_compile_for_caches_unchanged_history` | **KILLED** | `1 failed, 14 deselected in 0.28s` |
| `M11-LLR-6224.1-no-copy-list` | `postmortem_view.py` | `test_tc_8068_postmortem_compile_for_caches_unchanged_history` | **KILLED** | `1 failed, 14 deselected in 0.28s` |
| `M12-LLR-6224.2-ignore-stat-sig` | `postmortem_view.py` | `test_tc_8069_postmortem_cache_invalidates_on_edit_delete_or_swap` | **KILLED** | `1 failed, 14 deselected in 0.27s` |
