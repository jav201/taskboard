# Mutant battery — inc12B (batch 2026-12-23-batch-01)

**Result: 9/9 killed, 0 survived.**

| Mutant | File | Killer test | Status | Summary |
|---|---|---|---|---|
| `M01-LLR-6210.1-flush-timer-write` | `app.py` | `test_tc_8030_capture_flush_cancels_pending_timer` | **KILLED** | `1 failed, 12 deselected in 0.56s` |
| `M02-LLR-6210.1-flush-timer-noop` | `app.py` | `test_tc_8030_capture_flush_cancels_pending_timer` | **KILLED** | `1 failed, 12 deselected in 1.92s` |
| `M03-LLR-6210.2-flush-oserror` | `app.py` | `test_tc_8031_capture_flush_oserror_preserves_unsaved_and_recovery` | **KILLED** | `1 failed, 12 deselected in 0.56s` |
| `M04-LLR-6211.1-mixed-dates` | `test_report_cli.py` | `test_tc_8032_report_cli_resolve_report_day_and_no_frozen_today` | **KILLED** | `1 failed, 12 deselected in 0.33s` |
| `M05-LLR-6211.1-bracket` | `test_report_cli.py` | `test_tc_8032_report_cli_resolve_report_day_and_no_frozen_today` | **KILLED** | `1 failed, 12 deselected in 0.33s` |
| `M06-LLR-6212.1-no-stop` | `plan_view.py` | `test_tc_8034_plan_view_burst_debounce_deterministic_under_stall` | **KILLED** | `1 failed, 12 deselected in 2.01s` |
| `M07-LLR-6213.1-no-pause` | `test_milestone_row_at.py` | `test_tc_8035_milestone_board_frame_settles_viewport_before_refresh` | **KILLED** | `1 failed, 12 deselected in 0.69s` |
| `M08-LLR-6214.1-day-by-day` | `postmortem.py` | `test_tc_8036_postmortem_load_deterministic_op_counts` | **KILLED** | `1 failed, 12 deselected in 0.86s` |
| `M09-LLR-6214.2-wide-rescan` | `postmortem.py` | `test_tc_8037_postmortem_wide_deterministic_op_counts` | **KILLED** | `1 failed, 12 deselected in 1.57s` |
