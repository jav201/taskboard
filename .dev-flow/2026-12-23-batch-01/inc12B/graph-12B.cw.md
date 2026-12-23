# Code-Wire prototype — inc12B (app.py, CI determinism tests)

Differences from `graph-baseline-12B.cw.md` for inc12B (`US-6202`, `HLR-6210`–`HLR-6214`,
`I-12-3`). Every oracle value is read from `inc12B/examples/examples.json`.

## Nodes

CaptureView.on_text_area_changed
req: LLR-6210.1
in: object event
out: None
func: stops any existing self._timer and schedules self.set_timer(1.0, self._idle) on every pad edit
module: taskboard/app.py
examples: (TC-8030) schedules 1.0 s debounce timer in self._timer

CaptureView._idle
req: LLR-6210.1
in: (none)
out: None
func: clears self._timer, calls self._flush(), and repaints the capture view
module: taskboard/app.py
examples: (TC-8030) does not fire after an explicit flush because _flush stopped and cleared self._timer

CaptureView._flush
req: LLR-6210.1, LLR-6210.2
in: (none)
out: bool
func: CHANGED: stops and clears self._timer when not self._unsaved() or after inbox.write_pad succeeds; on OSError emits existing warning, returns False, preserves self._unsaved() and _quit_armed semantics, and adds 0 new .notify sites
module: taskboard/app.py
examples: (TC-8030, TC-8031) capture-guard-first yields [['flush', True], ['push', 'ConfirmModal']] with 0 extra flushes; capture-armed yields [['flush', False], ['push', 'ConfirmModal']]

TaskboardApp.action_quit
req: LLR-6210.1
in: (none)
out: None
func: flushes unsaved CaptureView before showing the quit confirmation modal when Plan drafts wait
module: taskboard/app.py
examples: (TC-8030) ctrl+q cancels pending autosave timer via CaptureView._flush

test_report_cli.resolve_report_day
req: LLR-6211.1, LLR-6211.2
in: str before; str after; list names
out: str
func: NEW: extracts ISO dates from report filenames in names, asserts a single consistent date d in {before, after}, and returns d; raises AssertionError on out-of-bracket, mixed, or missing dates
module: tests/test_report_cli.py
examples: (TC-8032, TC-8033) accepts same_day/rollover_next/rollover_prev; rejects out_of_bracket/mixed_dates/no_dated_files

test_report_cli.cli
req: LLR-6211.2
in: Path home; str *args; str stdin = ""; str io = "utf-8"
out: CompletedProcess
func: CHANGED: callers bracket each cli(...) call with (before, after) ISO dates and validate via resolve_report_day with 0 module-level TODAY references
module: tests/test_report_cli.py
examples: (TC-8033) replaces all 20 frozen TODAY references with per-call brackets

test_plan_view_app._run_burst_deterministic
req: LLR-6212.1
in: object pilot; object screen; str keys; object monkeypatch; float stall_s = 0.0
out: list
func: NEW: asserts plan_view.IDLE_MS == 120, intercepts PlanView.set_timer for screen._preview, types keys (optional mid-burst stall_s), asserts len(keys) schedules at 0.12 s, len(keys)-1 stopped prior timers, 0 eager read_plan calls, and 1 read_plan call on firing the sole live timer
module: tests/test_plan_view_app.py
examples: (TC-8034) burst_keys 'QA final 4' (10 keys, 9 stopped, 1 recompute, chip '4d') passes with stall_s=0.15

test_plan_view_app.test_at_5842_the_bars_live
req: LLR-6212.1
in: Path tmp_path; object monkeypatch
out: None
func: CHANGED: uses _run_burst_deterministic for the burst arm (shared with test_tc_6818[burst-one-preview]) instead of real wall-clock <120 ms timing
module: tests/test_plan_view_app.py
examples: (TC-8034) deterministic burst verification immune to loaded CI runners

test_milestone_row_at.board_frame
req: LLR-6213.1
in: TaskboardApp app; object pilot; tuple size
out: tuple
func: CHANGED: runs await pilot.resize_terminal(*grown), await pilot.pause(), app.refresh_view(), await pilot.pause() so #viewport height reflects grown before repaint
module: tests/test_milestone_row_at.py
examples: (TC-8035) test_AT_4601 (80x24) and test_AT_4602_folding (118x12) pass with zero '+N not shown' artifacts

test_postmortem_bounds.test_tc_7256_the_load_within_200_ms
req: LLR-6214.1
in: object load
out: None
func: retains the 200 ms wall-clock compile_postmortem check on 2,000 tasks and 50,000 records
module: tests/test_postmortem_bounds.py
examples: (TC-7256) existing wall-clock guard preserved alongside deterministic op-count check

test_postmortem_bounds.test_tc_7256_deterministic_op_counts
req: LLR-6214.1
in: object load
out: None
func: NEW: wraps dates.workdays_between, dates.Calendar.is_workday, and load.records iterator; asserts workdays_between == 0, is_workday <= 672, passes == 1 (yielded == 50,000), and exact performance.load_result match
module: tests/test_postmortem_bounds.py
examples: (TC-8036) kills DAY_BY_DAY and per-section rescan mutants deterministically on any CPU

test_postmortem_bounds.test_tc_7257_deterministic_op_counts
req: LLR-6214.2
in: object load
out: None
func: NEW: wraps postmortem.Days.__call__ on wide (1,000 entries, 1,997 weeks); asserts Days.__call__ <= 8,002 and exact performance.wide_result match
module: tests/test_postmortem_bounds.py
examples: (TC-8037) kills nested weeks x entries scan (>2,000,000 calls) deterministically on any CPU

## Entities

[Data: CaptureView._timer]
in: object
desc: pending 1.0 s Textual Timer scheduled by on_text_area_changed; stopped and cleared by _flush on clean no-op or successful write_pad

[Data: PlanView.IDLE_MS]
in: int
desc: 120 ms preview debounce interval asserted by _run_burst_deterministic

## Edges

CaptureView.on_text_area_changed ──▶ [Data: CaptureView._timer]
CaptureView._flush ──▶ [Data: CaptureView._timer]
CaptureView._idle ──▶ CaptureView._flush
TaskboardApp.action_quit ──▶ CaptureView._flush
[Data: CaptureView._timer] ──▶ CaptureView._idle
test_report_cli.cli ──▶ test_report_cli.resolve_report_day
test_plan_view_app.test_at_5842_the_bars_live ──▶ test_plan_view_app._run_burst_deterministic
[Data: PlanView.IDLE_MS] ──▶ test_plan_view_app._run_burst_deterministic
test_postmortem_bounds.test_tc_7256_deterministic_op_counts ──▶ test_postmortem_bounds.test_tc_7256_the_load_within_200_ms
