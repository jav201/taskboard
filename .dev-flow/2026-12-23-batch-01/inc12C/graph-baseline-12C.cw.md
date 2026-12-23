# Code-Wire baseline — inc12C (plan.py, plan_view.py, postmortem_view.py)

Shipped baseline on `eff9cbc` before inc12C (`US-6203`, Plan & Postmortem speed + small
guards `B8-4`, `B8-6`, `B8-7`, `B9-8`).

## Nodes

plan._real_days
req: LLR-5827.1
in: date start; date closed; Calendar cal
out: int
func: counts working days start..closed in a while loop with d += _ONE; overflows if closed == date.max
module: taskboard/plan.py
examples: (baseline) iterates day by day via cal.is_workday

plan._blocks
req: LLR-5827.1
in: Sequence busy; Calendar cal
out: list
func: normalizes busy solo intervals via dates.first_workday_after(start - _ONE, cal); raises OverflowError when start == date.min
module: taskboard/plan.py
examples: (baseline) b86_date_min_error_before is OverflowError: date value out of range

plan._layout
req: LLR-5829.2
in: Sequence steps; Sequence sizes; list blocks; Calendar cal; date first
out: tuple
func: lays steps forward calling dates.first_workday_after, dates.add_workdays, and dates.workdays_between per step and solo collision
module: taskboard/plan.py
examples: (baseline) incurs 418 workdays_between + 2,814 add_workdays calls across one keystroke schedule

plan._window
req: LLR-5829.2
in: date top; date? floor; Calendar cal
out: list
func: walks backward day by day with d -= _ONE up to SCAN_BACK workdays; underflows at date.min
module: taskboard/plan.py
examples: (baseline) loops 700+ days calling cal.is_workday

plan.schedule
req: LLR-5829.2
in: Sequence steps; Sequence sizes; Sequence busy; Calendar cal; date today; date? deadline
out: Schedule
func: builds blocks, lays forward and bare plans, builds _window, and runs bisection over _layout using per-day dates.* loops
module: taskboard/plan.py
examples: (baseline) keystroke_best_ms_before is 25.57 ms on Linux (~55 ms on Windows vs 50 ms budget)

PlanView._compose_frame
req: LLR-5842.8
in: PlanReading reading
out: dict
func: rebuilds plan_axis, head, all bar rows, all footer sections including board_rows, and keys on every cursor move and scroll; bars are padded to widths.bars without sub-80-col clipping
module: taskboard/plan_view.py
examples: (baseline) 4 cursor moves invoke plan_axis 4 times and board_rows 4 times; at 40x12 row 5 wraps onto row 6

PlanView._paint
req: LLR-5842.8
in: (none)
out: None
func: calls _compose_frame(self.reading) and _apply(frame) on every cursor move, scroll, or resize
module: taskboard/plan_view.py
examples: (baseline) repaints whole frame from scratch on every selection change

postmortem_view.compile_for
req: LLR-5970.6
in: Board board; object board_path; str project_id; date today
out: tuple
func: unconditionally calls history.read(board_path, every_kind=True) then compile_postmortem on every open and date tick
module: taskboard/postmortem_view.py
examples: (baseline) reads_on_two_unchanged_opens_before is 2; has_history_cache_before is False

## Entities

[Data: PlanView.DEFAULT_CSS]
in: str
desc: leaves #pv-head, #pv-bars, and #pv-foot with default text-wrap: wrap so rows wider than 16 cells at 40x12 wrap onto lower rows

## Edges

plan.schedule ──▶ plan._blocks
plan.schedule ──▶ plan._layout
plan.schedule ──▶ plan._window
PlanView._paint ──▶ PlanView._compose_frame
[Data: PlanView.DEFAULT_CSS] ──▶ PlanView._compose_frame
