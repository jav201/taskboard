# Test cases — inc12B (batch 2026-12-23-batch-01)

Full traceability table mapping every `inc12B` HLR (`HLR-6210`–`HLR-6214`) and LLR
(`LLR-6210.1`–`LLR-6214.2`) to executable tests in `tests/test_batch12_inc12b.py`.

| Req/Case | Test ID | Test function (`tests/test_batch12_inc12b.py`) | Oracle / Assertion |
|---|---|---|---|
| `HLR-6210/1` | `AT-6210` | `test_at_6210_capture_flush_timer_hygiene` | End-to-end `CaptureView._flush` timer cancellation on clean no-op / successful save and `OSError` preservation |
| `LLR-6210.1/1` | `TC-8030` | `test_tc_8030_capture_flush_cancels_pending_timer` | After explicit `_flush()` on dirty pad or clean no-op, `view._timer is None` and waiting >1.0 s triggers 0 delayed `_idle()` flushes |
| `LLR-6210.2/1` | `TC-8031` | `test_tc_8031_capture_flush_oserror_preserves_unsaved_and_recovery` | Forced `OSError` returns `False`, keeps `view._unsaved() is True`, emits warning; subsequent recovery flush returns `True` and clears `view._timer` |
| `HLR-6211/1` | `AT-6211` | `test_at_6211_report_cli_midnight_immunity` | `tests/test_report_cli.py` holds zero frozen `TODAY` references and brackets every CLI run across midnight rollover |
| `LLR-6211.1/1` | `TC-8032` | `test_tc_8032_report_cli_resolve_report_day_and_no_frozen_today` | Zero `\bTODAY\b` tokens in `tests/test_report_cli.py`; `resolve_report_day` passes `same_day`/`rollover_next`/`rollover_prev` and rejects out-of-bracket, mixed, and dateless cases |
| `LLR-6211.2/1` | `TC-8033` | `test_tc_8033_report_cli_brackets_subprocess_and_bytes` | `cli(...)` attaches `(day_before, day_after)` bracket; `resolve_report_day` validates emitted paths, `reports/` listing, and `test_TC_4107` byte equality |
| `HLR-6212/1` | `AT-6212` | `test_at_6212_plan_view_burst_no_wall_clock_flake` | Deterministic `set_timer` burst debounce used by `test_at_5842_the_bars_live` and `test_tc_6818_the_preview_after_each_idle` survives injected 0.15 s stall |
| `LLR-6212.1/1` | `TC-8034` | `test_tc_8034_plan_view_burst_debounce_deterministic_under_stall` | `_run_burst_deterministic` pins `IDLE_MS == 120`, observes 10 schedules at `0.12 s`, 9 stopped prior timers, 0 eager reads, 1 fired read with full `"QA final 4"` and `"4d"` chip under `0.15 s` stall |
| `HLR-6213/1` | `AT-6213` | `test_at_6213_milestone_folding_deterministic` | `board_frame` settles `#viewport` before `refresh_view()` and `test_AT_4602_folding` passes 3/3 consecutive runs with zero `+N not shown` artifacts |
| `LLR-6213.1/1` | `TC-8035` | `test_tc_8035_milestone_board_frame_settles_viewport_before_refresh` | `#viewport.size.height` at the moment `app.refresh_view()` runs inside `board_frame` already equals `vp_before + status_h` |
| `HLR-6214/1` | `AT-6214` | `test_at_6214_postmortem_op_counts_cpu_independent` | `TC-7256` and `TC-7257` deterministic op-count checks pass and deterministically kill `DAY_BY_DAY` (`dates.workdays_between`) on any CPU |
| `LLR-6214.1/1` | `TC-8036` | `test_tc_8036_postmortem_load_deterministic_op_counts` | `test_tc_7256_deterministic_op_counts` enforces `workdays_between == 0`, `is_workday <= 672`, `records` passes `== 1` (`50,000` yielded), and `performance.load_result` equality |
| `LLR-6214.2/1` | `TC-8037` | `test_tc_8037_postmortem_wide_deterministic_op_counts` | `test_tc_7257_deterministic_op_counts` enforces `Days.__call__ <= 8,002` across `1,000` entries / `1,997` weeks and `performance.wide_result` equality |
