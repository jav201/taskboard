# Code-Wire prototype — inc10B (models.py, lens.py, strip.py, views.py)

Differences from `graph-baseline-10B.cw.md` for inc10B (`US-6003`–`US-6004`, `HLR-6010`–`HLR-6015`).
Every measured value is read from `inc10B/examples/examples.json`.

## Nodes

default_calendar
req: LLR-6015.3
in: (none)
out: Calendar
func: NEW (I-10-1): returns `Calendar(holidays=_board_holidays(("MX", "US"), (), (), date.today().year))` with zero `Board` construction and zero `history.snapshot()` calls
module: taskboard/models.py
examples: (TC-7614) `default_calendar().holidays` has `internals.default_calendar_holiday_count_2026` (176) dates and invokes `Board.__init__` 0 times

board_calendar
req: LLR-6015.3
in: Board board
out: Calendar
func: CHANGED: delegates non-dict / absent `settings["calendar"]` to `default_calendar()` (single source of truth)
module: taskboard/models.py
examples: (TC-7614) bare board `board_calendar(b).holidays == default_calendar().holidays`

_board_from_raw
req: LLR-6015.1
in: object raw; str|Path path
out: Board
func: CHANGED: passes `_baseline=False` to `Board(projects, tasks, Path(path), settings, phases, _baseline=False)` so foreign read-only boards take 0 history baselines
module: taskboard/lens.py
examples: (TC-7612) reading foreign boards invokes `history.snapshot()` 0 times

LensBoard.__init__
req: LLR-6014.1, LLR-6015.1
in: list projects; list tasks; Board open_board; list phases; tuple? label = None; str? tag = None; dict? origins = None; dict? board_calendars = None
out: None
func: CHANGED: passes `_baseline=False` to `super().__init__` (0 unused `history.snapshot()`) and stores `self.board_calendars = dict(board_calendars) if board_calendars else {}`
module: taskboard/lens.py
examples: (TC-7612) composing `LensBoard` invokes `history.snapshot()` 0 times

LensBoard.calendar_for
req: LLR-6014.1
in: str? project_id
out: Calendar
func: NEW (I-10-2): looks up `self.origins.get(("project", project_id))`; for a foreign project (`not rec.own`) returns `self.board_calendars.get(rec.board_id)` when present; for own projects or unknown/None ids returns live `board_calendar(self.open_board)`
module: taskboard/lens.py
examples: (TC-7610) foreign project returns `lens_calendar.foreign_board_holidays`; own project returns live `lens_calendar.open_board_holidays`

LensBoard.log_next
req: LLR-6015.2
in: iterable records = (); bool undo = False
out: None
func: NEW (E5-B9-2, B9-5): delegates directly to `self.open_board.log_next(records, undo=undo)` so `save()` / `save_atomic()` flushes queued records and `undo=True` into `open_board`'s `history.jsonl` and leaves `self._log_queue` empty and `self._log_undo` false
module: taskboard/lens.py
modify: [I/O: history.jsonl] (delegated via open_board)
examples: (TC-7613) `lens.log_next([rec], undo=True)` + `lens.save()` writes `rec` with `undo: true` to `open_board`'s log and leaves `lens._log_queue == []`

compose
req: LLR-6014.1, LLR-6015.1
in: iterable srcs; str? open_board_id; str? tag
out: LensBoard
func: CHANGED: degenerate fallback passes `_baseline=False`; computes `board_calendars[entry_id] = board_calendar(board)` once per readable source board and passes it to `LensBoard`; keeps `Origin` 5-field `NamedTuple` unchanged
module: taskboard/lens.py
examples: (TC-7610) `Origin._fields == internals.origin_fields`; `compose([], None, None)` invokes `history.snapshot()` 0 times

echo_entry
req: LLR-6011.1, LLR-6011.2
in: Board board; tuple? selection; str text; date today
out: Echo
func: CHANGED: in the `resolved` branch resolves `cal = board.calendar_for(project.id)` when present else `models.board_calendar(board)`, computes `days = max(0, models._workdays_between(opened, today, cal))` (0 when `opened` is None or > `today`), and formats `resolves «{rb.text}» · open {days} wd`
module: taskboard/strip.py
examples: (TC-7602) `e4` opened `2026-12-09` on `2026-12-17` → `resolve_echo.e4_across_weekend.prefix` (`open 6 wd`)
examples: (TC-7603) future `opened` or unparsable `rb.at` → `open 0 wd` without raising

_board_cal_for
req: LLR-6014.2
in: Board board; str? project_id; Calendar fallback
out: Calendar
func: NEW: returns `board.calendar_for(project_id)` when `getattr(board, "calendar_for", None)` is not None and `project_id is not None`, else `fallback`
module: taskboard/views.py
examples: (TC-7611) `LensBoard` + foreign project returns foreign calendar; plain `Board` returns `fallback`

silent_wd
req: LLR-6015.3
in: str? next_iso; date today; Calendar? cal = None
out: int
func: CHANGED: when `cal is None` calls `models.default_calendar()` instead of constructing a throwaway `Board`
module: taskboard/views.py
examples: (TC-7614) `silent_wd("2026-12-15", date(2026, 12, 17))` constructs 0 `Board`s and invokes `history.snapshot()` 0 times

_log_rows
req: LLR-6014.2
in: list projs; GanttAxis ax; object geo; int label_w; int chip_w; int w; object sel; date today; Calendar? cal = None; dict? cals = None
out: list[str]
func: CHANGED: selects each lane's calendar `cals.get(sp.project.id, cal)` when `cals` is provided, so foreign board lanes count silence on their origin board calendar
module: taskboard/views.py
examples: (TC-7611) foreign lane chip reads `2wd` while open lane reads `3wd` (`lens_calendar`)

_roadblock_row
req: LLR-6010.1, LLR-6010.2, LLR-6014.2
in: _StageProj sp; Roadblock rb; int width; int owner_w; bool selected; date today; dict people; Calendar? cal = None
out: str
func: CHANGED: uses `cal_use = cal if cal is not None else models.default_calendar()`, computes `age = max(0, models._workdays_between(opened, today, cal_use))`, and formats `since {entries.day_label(opened)} · {age}wd` (24 cells at ≥ 180, 22 below 180; `since ?` if unparsable)
module: taskboard/views.py
examples: (TC-7600) `e4` on `2026-12-17` → `open_age.e4_g3.since_text` (`since Wed Dec 9 · 6wd`)
examples: (TC-7601) future `opened` → `since Tue Dec 22 · 0wd`; unparsable → `since ?`

_roadblock_rows
req: LLR-6010.1, LLR-6014.2
in: list projs; int width; object sel; dict rows; int top; date today; dict people; Calendar? cal = None; dict? cals = None
out: list[str]
func: CHANGED: passes each roadblock's per-project calendar `cals.get(sp.project.id, cal)` to `_roadblock_row`
module: taskboard/views.py
examples: (TC-7611) foreign row shows `2wd` open / `2wd` silent while open row shows `3wd` / `3wd`

_thread_lines
req: LLR-6012.3, LLR-6014.2
in: list projs; object sel; int width; int height; date today; dict people; Calendar? cal = None; dict? cals = None
out: list[str]
func: CHANGED: ranks all-resolved fallback by `max(0, models._workdays_between(o, r, pcal))` and counts silence on the picked project's calendar `pcal`
module: taskboard/views.py
examples: (TC-7606) all-resolved fallback picks `retro.thread_pick.block_b.text` (`2wd > 1wd`)
examples: (TC-7611) foreign silent roadblock THREAD reads `· 2wd`

_retro_facts
req: LLR-6012.1, LLR-6012.2, LLR-6014.2
in: Board board; Project project; date today; Calendar? cal = None
out: list[tuple[str, str]]
func: CHANGED: resolves `cal_use = cal if cal is not None else _board_cal_for(board, project.id, models.board_calendar(board))`, counts roadblock held time as `max(0, models._workdays_between(o, r, cal_use))`, emits `{len(blocks)} roadblocks · {total} wd blocked in total` and `longest: «{longest.text}» · {held}wd · {owner}`, and emits stage slip `{st.name} ended {md}, {slip} wd after its plan ({end_md})` only when `closed > end` and `slip = models._workdays_between(end, closed, cal_use) > 0`
module: taskboard/views.py
examples: (TC-7604) Campaña Q4 → `retro.q4_facts` (`9 wd blocked in total`, `5wd`, `2 wd after its plan`)
examples: (TC-7605) `retro.weekend_slip` (Fri Nov 6 → Sun Nov 8, `0 wd`) emits no late-stage line

_retro_rows
req: LLR-6012.3, LLR-6014.2
in: Board board; _StageProj sp; int width; int height; object sel; dict rows; int top; date today; Calendar? cal = None
out: list[str]
func: CHANGED: resolves `cal_use`, passes it to `_retro_facts`, and formats each row's duration as `{md_o} → {md_r} · held {held}wd` fitted to 26 cells
module: taskboard/views.py
examples: (TC-7606) Campaña Q4 rows match `retro.q4_rows[*].mid` (`held 3wd`, `held 5wd`, `held 1wd`)

stage_gantt
req: LLR-6014.2
in: Board board; StageScope scope; object sel; date today; int width; int height; str search_query = ""
out: tuple[Text, dict]
func: CHANGED: computes `cal = models.board_calendar(board)` once and `cals = {sp.project.id: _board_cal_for(board, sp.project.id, cal) for sp in projs}`, threading `cals` to `_log_rows`, `_roadblock_rows`, `_thread_lines`, and `cals[p0.project.id]` to `_retro_rows`
module: taskboard/views.py
examples: (TC-7611) lens stage gantt displays `2wd` for foreign board and `3wd` for open board in one frame

_flow_cycle_times
req: LLR-6013.1, LLR-6013.3
in: dict intervals; list[str] phases; Calendar? cal = None
out: dict[str, tuple[int|None, int]]
func: CHANGED: counts each closed interval (`end.date() >= start.date()`) via `models._workdays_between(start.date(), end.date(), cal_use)` (`cal_use = cal or models.default_calendar()`), skips `end.date() < start.date()`, and computes integer half-up median via `plan._median(vals)`
module: taskboard/views.py
examples: (TC-7607) `flow.divergence.default` → `Backlog: 2`, `Doing: 3`; `holiday_aug_05` → `Backlog: 1`, `Doing: 2`
examples: (TC-7609) weekend-only → `0`; `0001-01-01`/`9999-12-31` → `flow.edges.edge_*_wd` with 0 exceptions

_flow_format_median
req: LLR-6013.1
in: int|float median
out: str
func: CHANGED: formats whole working-day median as `f"{int(median)}wd"`
module: taskboard/views.py
examples: (TC-7607) `3` → `"3wd"`

render_flow
req: LLR-6013.1, LLR-6013.2
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None
out: Text
func: CHANGED: computes `cal = models.board_calendar(board)` and passes it to `_flow_cycle_times(intervals, phases, cal)`; keeps `_flow_heatmap` (8-week calendar days) and `_flow_throughput` unchanged
module: taskboard/views.py
examples: (TC-7607) shipped fixture renders `2wd` and `3wd`
examples: (TC-7608) 8-week calendar heatmap unchanged across weekends/holidays

present_entries_block
req: LLR-6014.2, LLR-6015.3
in: Board board; iterable project_ids; date today; int width; bool project_suffix = False; int? max_lines = None
out: list[str]
func: CHANGED: resolves per-project calendar `_board_cal_for(board, p.id, cal)` for each project's `_entry_ctx`; `present_entry_tail`/`present_entry_row` read `ctx[2]` directly (dead `_ctx_cal` helper removed)
module: taskboard/views.py
examples: (TC-7611) lens view 3 LOG block draws `2wd` for foreign project and `3wd` for open project

present_entries_data
req: LLR-6014.2, LLR-6015.3
in: Board board; iterable project_ids; date today
out: dict[str, list[str]]
func: CHANGED: resolves per-project calendar `_board_cal_for(board, p.id, cal)` for each project's `_entry_ctx`
module: taskboard/views.py
examples: (TC-7611) lens `x` deck rows carry `2wd` for foreign project and `3wd` for open project

legend_entries
req: LLR-6013.2, LLR-6015.3
in: str mode; Board board; date? today = None; int width = 96; int height = 30; bool show_archived = False; TeamState? team_state = None; str team_filter = "equipo"; str? selected_id = None; str? gantt_focus = None; str? gantt_previous = None; str kanban_presentation = "grouped"; str kanban_group = "project"; str? kanban_focus = None
out: list[tuple[str, str]]
func: CHANGED: `"flow"` legend first row reads `(c("3wd", "ink"), "median working days in phase (closed)")` (37 ≤ 44 cells); `"gantt"` milestone class row uses exported `MILESTONE_CLASS_SUFFIX` (`I-10-3`)
module: taskboard/views.py
examples: (TC-7608) `"flow"` legend first row matches `flow.edges.legend_swatch` / `legend_meaning`
examples: (TC-7614) `views.MILESTONE_CLASS_SUFFIX == internals.milestone_class_suffix`

## Entities

[Data: Origin]
in: NamedTuple
desc: UNCHANGED: 5-field `NamedTuple(board_id, board_name, board_colour, own, original_id)` in `taskboard/lens.py` (`LLR-5625.1`)

[Data: MILESTONE_CLASS_SUFFIX]
in: str
desc: NEW (I-10-3): `" · a milestone class"` exported by `taskboard/views.py` for consumption by `taskboard/modals.py` in `inc10C`

[I/O: history.jsonl]
desc: append-only board history sidecar written by `open_board._log_write` after `save()` / `save_atomic()`, now fed by `LensBoard.log_next`

[Interface: plan._median]
desc: integer half-up median `xs[k//2]` (odd) / `(xs[k//2-1] + xs[k//2] + 1) // 2` (even) in `taskboard/plan.py`

## Edges

default_calendar ──▶ board_calendar
default_calendar ──▶ silent_wd
default_calendar ──▶ _roadblock_row
default_calendar ──▶ _flow_cycle_times
board_calendar ──▶ compose
board_calendar ──▶ LensBoard.calendar_for
board_calendar ──▶ echo_entry
board_calendar ──▶ render_flow
board_calendar ──▶ stage_gantt
board_calendar ──▶ present_entries_block
board_calendar ──▶ present_entries_data
compose ──▶ LensBoard.__init__
compose ──▶ [Data: Origin]
LensBoard.calendar_for ──▶ _board_cal_for
LensBoard.calendar_for ──▶ echo_entry
LensBoard.log_next ──▶ [I/O: history.jsonl]
_board_cal_for ──▶ stage_gantt
_board_cal_for ──▶ present_entries_block
_board_cal_for ──▶ present_entries_data
_board_cal_for ──▶ _retro_facts
stage_gantt ──▶ _log_rows
stage_gantt ──▶ _roadblock_rows
stage_gantt ──▶ _thread_lines
stage_gantt ──▶ _retro_rows
_roadblock_rows ──▶ _roadblock_row
_retro_rows ──▶ _retro_facts
_log_rows ──▶ silent_wd
_roadblock_row ──▶ silent_wd
_thread_lines ──▶ silent_wd
render_flow ──▶ _flow_cycle_times
render_flow ──▶ _flow_format_median
[Interface: plan._median] ──▶ _flow_cycle_times
[Data: MILESTONE_CLASS_SUFFIX] ──▶ legend_entries
