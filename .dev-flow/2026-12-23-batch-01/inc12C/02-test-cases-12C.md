# Test cases — inc12C (batch 2026-12-23-batch-01)

Full traceability table mapping every `inc12C` HLR (`HLR-6220`–`HLR-6224`) and LLR
(`LLR-6220.1`–`LLR-6224.2`) to executable tests in `tests/test_batch12_inc12c.py`.

| Req/Case | Test ID | Test function (`tests/test_batch12_inc12c.py`) | Oracle / Assertion |
|---|---|---|---|
| `HLR-6220/1` | `AT-6220` | `test_at_6220_plan_fast_ordinal_scheduling_and_equivalence` | Fast ordinal `_WorkdayTable` produces exact baseline schedules with 0 `dates.*` calls on plain `Calendar` and stays `<50 ms` |
| `LLR-6220.1/1` | `TC-8060` | `test_tc_8060_workday_table_matches_custom_calendar_and_subclass` | `_WorkdayTable` matches `dates.*` across custom weekends/holidays, out-of-window fallback, and `Calendar` subclass overrides |
| `LLR-6220.2/1` | `TC-8061` | `test_tc_8061_schedule_keystroke_zero_dates_calls_and_fast` | Keystroke `schedule(...)` makes `0` `dates.workdays_between` and `0` `dates.add_workdays` calls, matches `keystroke_schedule_result`, and runs `<50 ms` |
| `HLR-6221/1` | `AT-6221` | `test_at_6221_plan_boundary_dates_no_overflow` | End-to-end `B8-6` boundary-date safety across `_blocks`, `_window`, `_real_days`, and `schedule` |
| `LLR-6221.1/1` | `TC-8062` | `test_tc_8062_blocks_and_schedule_handle_date_min_solo_slot` | `_blocks([(date.min, date(1, 1, 5), "early")], cal)` returns `[(date(1, 1, 1), date(1, 1, 5), "early")]` and `schedule` succeeds without `OverflowError` |
| `LLR-6221.2/1` | `TC-8063` | `test_tc_8063_window_schedule_and_real_days_handle_date_min_max` | `_window(date(1, 1, 5), None, cal)`, `schedule(..., today=date.min, deadline=date(1, 1, 10))`, and `_real_days(date.max, date.max, cal)` succeed without `OverflowError` |
| `HLR-6222/1` | `AT-6222` | `test_at_6222_plan_view_incremental_cache_and_identity` | End-to-end `B8-4` incremental cache hits on cursor moves + 100% plain/span frame identity across sizes |
| `LLR-6222.1/1` | `TC-8064` | `test_tc_8064_plan_view_cursor_moves_skip_axis_and_board_rows` | 4 cursor moves invoke `plan_axis` `0` times and `board_rows` `0` times; text edit (`_preview`) and resize invalidate cache cleanly |
| `LLR-6222.2/1` | `TC-8065` | `test_tc_8065_plan_view_cached_frame_matches_uncached_plain_and_spans` | Cached `_compose_frame` produces 100% plain-and-span identical `#pv-head`, `#pv-bars`, `#pv-foot`, `#pv-keys` vs uncached compose at `196x62`, `118x30`, `80x24` |
| `HLR-6223/1` | `AT-6223` | `test_at_6223_plan_view_narrow_clip_and_wide_identity` | End-to-end `B8-7` sub-80-col bar clipping without wrapping while keeping ≥80-col output byte-identical |
| `LLR-6223.1/1` | `TC-8066` | `test_tc_8066_plan_view_clips_bars_at_40x12_and_60x16` | At `40x12` and `60x16`, `#pv-bars` uses `text-wrap: nowrap`, each bar row has `cell_len <= max(0, w - widths.field)`, and row 6 (`- Mockups`) carries `"task"` on row 6 |
| `LLR-6223.2/1` | `TC-8067` | `test_tc_8067_plan_view_80_and_wider_unchanged` | At `80x24`, `118x30`, and `196x62`, `widths.bars == w - widths.field` and `test_tc_6869_under_80x24` passes unchanged |
| `HLR-6224/1` | `AT-6224` | `test_at_6224_postmortem_history_cache_hit_and_invalidation` | End-to-end `B9-8` `stat`-keyed history cache hits on unchanged opens and invalidates on append, deletion, `OSError`, and reader swap |
| `LLR-6224.1/1` | `TC-8068` | `test_tc_8068_postmortem_compile_for_caches_unchanged_history` | Two `compile_for` calls on unchanged `history.jsonl` call `history.read` `1` time, `compile_postmortem` `2` times, return fresh list copies, and cap `_HISTORY_CACHE` at `16` entries |
| `LLR-6224.2/1` | `TC-8069` | `test_tc_8069_postmortem_cache_invalidates_on_edit_delete_or_swap` | Appending to `history.jsonl`, deleting/corrupting it (`OSError`), or replacing `history.read` invalidates/bypasses `_HISTORY_CACHE` immediately |
