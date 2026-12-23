# Code-Wire prototype — inc12C (plan.py, plan_view.py, postmortem_view.py)

Differences from `graph-baseline-12C.cw.md` for inc12C (`US-6203`, `HLR-6220`–`HLR-6224`,
`I-12-3`, `B8-4`, `B8-6`, `B8-7`, `B9-8`). Every oracle value is read from
`inc12C/examples/examples.json`.

## Nodes

plan._WorkdayTable
req: LLR-6220.1, LLR-6220.2
in: Calendar cal; int lo; int hi
out: object
func: NEW: builds cumulative workday counts and workday-ordinal array once over [lo, hi] when type(cal) is Calendar; provides O(1) first_after, last_on_or_before, add_workdays, workdays_between, and window slice with seamless fallback out of bounds or for Calendar subclasses
module: taskboard/plan.py
examples: (TC-8060, TC-8061) 0 dates.workdays_between and 0 dates.add_workdays calls on keystroke benchmark; identical Schedule results

plan._real_days
req: LLR-6221.2
in: date start; date closed; Calendar cal
out: int
func: CHANGED: stops cleanly when d == date.max before incrementing by _ONE so date.max never overflows
module: taskboard/plan.py
examples: (TC-8063) _real_days(date.max, date.max, cal) returns 1 without OverflowError

plan._blocks
req: LLR-6221.1
in: Sequence busy; Calendar cal; object? wd = None
out: list
func: CHANGED: computes first working day on or after start without evaluating start - _ONE (and uses wd when provided), preventing OverflowError on date.min
module: taskboard/plan.py
examples: (TC-8062) _blocks([(date.min, date(1, 1, 5), 'early')], cal) returns [(date(1, 1, 1), date(1, 1, 5), 'early')]

plan._layout
req: LLR-6220.1, LLR-6220.2
in: Sequence steps; Sequence sizes; list blocks; Calendar cal; date first; object? wd = None
out: tuple
func: CHANGED: uses _WorkdayTable ordinal arithmetic when wd is active (fast int block collisions and O(1) workday math), preserving exact Row output and Calendar subclass fallback
module: taskboard/plan.py
examples: (TC-8060, TC-8061) matches keystroke_schedule_result bit-for-bit with 0 dates.* calls

plan._window
req: LLR-6220.1, LLR-6221.2
in: date top; date? floor; Calendar cal; object? wd = None
out: list
func: CHANGED: slices _WorkdayTable workday ordinals in O(1) when in bounds and guards d == date.min before d -= _ONE on fallback
module: taskboard/plan.py
examples: (TC-8060, TC-8063) handles date(1, 1, 5) down to date.min without OverflowError

plan.schedule
req: LLR-6220.1, LLR-6220.2, LLR-6221.1, LLR-6221.2
in: Sequence steps; Sequence sizes; Sequence busy; Calendar cal; date today; date? deadline
out: Schedule
func: CHANGED: builds _WorkdayTable once for plain Calendar, guards date.min arithmetic for first/total/previous-workday, and runs integer-ordinal bisection fits() before materializing final Row objects
module: taskboard/plan.py
examples: (TC-8060, TC-8061, TC-8062, TC-8063) keystroke drops well under 50 ms with 0 dates.* calls and exact baseline output

PlanView._compose_frame
req: LLR-6222.1, LLR-6222.2, LLR-6223.1, LLR-6223.2
in: PlanReading reading
out: dict
func: CHANGED: reuses _frame_cache keyed by (id(reading), w, h, lines, blank_text, n_tasks, unreadable) for ax, geo, head, keys, invariant footer tail, and per-line bar_cache; clips each bar row to max(0, w - widths.field) when narrower than widths.bars (B8-7)
module: taskboard/plan_view.py
examples: (TC-8064, TC-8065, TC-8066, TC-8067) 4 cursor moves invoke plan_axis 0 times and board_rows 0 times; at 40x12 row 6 keeps its 'task' chip

PlanView._paint
req: LLR-6222.1
in: (none)
out: None
func: calls _compose_frame(self.reading) (hitting _frame_cache on cursor move/scroll) and _apply(frame)
module: taskboard/plan_view.py
examples: (TC-8064, TC-8065) identical Text output with incremental widget updates

postmortem_view._clear_history_cache
req: LLR-6224.1
in: (none)
out: None
func: NEW: clears _HISTORY_CACHE cleanly
module: taskboard/postmortem_view.py
examples: (TC-8068) resets module history cache between isolated test runs

postmortem_view.compile_for
req: LLR-6224.1, LLR-6224.2
in: Board board; object board_path; str project_id; date today
out: tuple
func: CHANGED: checks os.stat(history_path(board_path)) against _HISTORY_CACHE keyed by resolved path storing (st_mtime_ns, st_size, id(history.read), records, skipped) capped at 16 boards; serves list(records) on stat+reader match; evicts on OSError/stat change/reader change and calls history.read fresh; always runs compile_postmortem
module: taskboard/postmortem_view.py
examples: (TC-8068, TC-8069) 2 unchanged opens invoke history.read 1 time; append or deletion invalidates immediately

## Entities

[Data: PlanView.DEFAULT_CSS]
in: str
desc: CHANGED: sets text-wrap: nowrap and text-overflow: clip on #pv-head, #pv-bars, and #pv-foot so narrow terminals clip horizontally instead of wrapping

[Data: PlanView._frame_cache]
in: dict
desc: NEW: per-screen cache of reading/size invariant frame parts (ax, geo, head, keys, foot_tail, bar_cache) invalidated on reading, size, or line-count change

[Data: postmortem_view._HISTORY_CACHE]
in: dict
desc: NEW: bounded (max 16) stat-keyed cache mapping resolved history.jsonl path to (st_mtime_ns, st_size, id(history.read), records, skipped)

## Edges

plan.schedule ──▶ plan._WorkdayTable
plan.schedule ──▶ plan._blocks
plan.schedule ──▶ plan._layout
plan.schedule ──▶ plan._window
plan._blocks ──▶ plan._WorkdayTable
plan._layout ──▶ plan._WorkdayTable
plan._window ──▶ plan._WorkdayTable
PlanView._paint ──▶ PlanView._compose_frame
PlanView._compose_frame ──▶ [Data: PlanView._frame_cache]
[Data: PlanView.DEFAULT_CSS] ──▶ PlanView._compose_frame
postmortem_view.compile_for ──▶ [Data: postmortem_view._HISTORY_CACHE]
postmortem_view._clear_history_cache ──▶ [Data: postmortem_view._HISTORY_CACHE]
