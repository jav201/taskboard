# Code-Wire baseline — inc12B (app.py, CI determinism tests)

Shipped baseline on `43e440c` before inc12B (`US-6202`, zero-flake cross-platform CI and
`CaptureView._flush` timer hygiene).

## Nodes

CaptureView.on_text_area_changed
req: LLR-4407.15
in: object event
out: None
func: stops any existing self._timer and schedules self.set_timer(1.0, self._idle) on every pad edit
module: taskboard/app.py
examples: (baseline) schedules 1.0 s debounce timer stored in self._timer

CaptureView._idle
req: LLR-4407.15
in: (none)
out: None
func: clears self._timer, calls self._flush(), and repaints the capture view
module: taskboard/app.py
examples: (baseline) fires 1.0 s after last edit even if an explicit flush already saved the pad

CaptureView._flush
req: LLR-4407.15
in: (none)
out: bool
func: returns True when not self._unsaved(), else writes stripped pad text via inbox.write_pad; warns and returns False on OSError; never stops or clears self._timer
module: taskboard/app.py
examples: (baseline) flush_cancels_timer_before is False; delayed _idle triggers redundant second flush

TaskboardApp.action_quit
req: LLR-5860.6
in: (none)
out: None
func: flushes unsaved CaptureView before showing the quit confirmation modal when Plan drafts wait
module: taskboard/app.py
examples: (baseline) ctrl+q flushes pad cleanly but leaves CaptureView._timer running

test_report_cli.cli
req: LLR-4101.1
in: Path home; str *args; str stdin = ""; str io = "utf-8"
out: CompletedProcess
func: invokes python -m taskboard subprocess in tests referencing module-level frozen TODAY = date.today().isoformat()
module: tests/test_report_cli.py
examples: (baseline) has_frozen_today_before is True (20 TODAY references); fails across UTC midnight rollover

test_plan_view_app.test_at_5842_the_bars_live
req: LLR-5842.7
in: Path tmp_path; object monkeypatch
out: None
func: types 10 burst keys sequentially and asserts real wall-clock debounce produces exactly 1 read_plan call
module: tests/test_plan_view_app.py
examples: (baseline) flakes if sequential pilot.press calls exceed real 120 ms IDLE_MS on loaded runners

test_milestone_row_at.board_frame
req: LLR-5671.3
in: TaskboardApp app; object pilot; tuple size
out: tuple
func: calls pilot.resize_terminal(*grown), then immediately calls app.refresh_view() before await pilot.pause()
module: tests/test_milestone_row_at.py
examples: (baseline) pause_before_refresh_before is False; stale #viewport height causes test_AT_4602_folding failure

test_postmortem_bounds.test_tc_7256_the_load_within_200_ms
req: LLR-5942.4
in: object load
out: None
func: times compile_postmortem on 2,000 tasks and 50,000 records against 200 ms wall-clock threshold only
module: tests/test_postmortem_bounds.py
examples: (baseline) no deterministic operation-count spy; DAY_BY_DAY mutant has thin CPU-dependent margin

## Entities

[Data: CaptureView._timer]
in: object
desc: pending 1.0 s Textual Timer scheduled by on_text_area_changed; cleared by _idle and on_unmount but not by _flush

[Data: PlanView.IDLE_MS]
in: int
desc: 120 ms preview debounce interval read by PlanView.on_text_area_changed

## Edges

CaptureView.on_text_area_changed ──▶ [Data: CaptureView._timer]
CaptureView._idle ──▶ CaptureView._flush
TaskboardApp.action_quit ──▶ CaptureView._flush
[Data: CaptureView._timer] ──▶ CaptureView._idle
[Data: PlanView.IDLE_MS] ──▶ test_plan_view_app.test_at_5842_the_bars_live
