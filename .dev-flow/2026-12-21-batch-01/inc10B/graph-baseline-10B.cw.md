# Code-Wire baseline — inc10B (models.py, lens.py, strip.py, views.py) at main 488facf

Baseline slice of the nodes inc10B touches on `main` (`488facf`, stacked on `inc10A` `1adc1ee`).
Every measured value comes from `inc10B/examples/examples.json`.

## Nodes

board_calendar
req: LLR-6015.3
in: Board board
out: Calendar
func: reads `board.settings.get("calendar")` leniently; when absent or non-dict uses `("MX", "US"), (), ()` inline (no standalone `default_calendar()` helper)
module: taskboard/models.py
examples: (TC-7614) bare board → `internals.default_calendar_holiday_count_2026` (176) holidays

_board_from_raw
req: LLR-6015.1
in: object raw; str|Path path
out: Board
func: parses a foreign board JSON object read-only and builds `Board(projects, tasks, Path(path), settings, phases)` with default `_baseline=True` (taking an unused `history.snapshot()`)
module: taskboard/lens.py
examples: (TC-7612) reading 1 foreign board invokes `history.snapshot()` once

LensBoard.__init__
req: LLR-6014.1, LLR-6015.1
in: list projects; list tasks; Board open_board; list phases; tuple? label = None; str? tag = None; dict? origins = None
out: None
func: calls `super().__init__(..., _baseline=True)` (unused `history.snapshot()`); stores `open_board`, `origins`, `tag`, `label`, `people`, `marks`; stores no per-origin calendars and does not override `log_next`
module: taskboard/lens.py
examples: (TC-7612) constructing `LensBoard` invokes `history.snapshot()` once

compose
req: LLR-6014.1, LLR-6015.1
in: iterable srcs; str? open_board_id; str? tag
out: LensBoard
func: merges phases, remaps foreign ids with `<entry_id>:`, builds 5-field `Origin` map, and returns `LensBoard`; degenerate fallback builds `Board([], [], Path("board.json"))` with default `_baseline=True`; discards each foreign board's calendar settings
module: taskboard/lens.py
examples: (TC-7610) foreign project calendar is unavailable after `compose`

echo_entry
req: LLR-6011.1, LLR-6011.2
in: Board board; tuple? selection; str text; date today
out: Echo
func: parses entry strip line; in the `resolved` branch computes `days = (today - date.fromisoformat(rb.at)).days` (calendar days) and formats `resolves «{rb.text}» · open {days} days`
module: taskboard/strip.py
examples: (TC-7602) `e4` opened `2026-12-09` on `2026-12-17` → `open 8 days` (`resolve_echo.e4_across_weekend.calendar_days`)

silent_wd
req: LLR-6015.3
in: str? next_iso; date today; Calendar? cal = None
out: int
func: counts working days strictly after `next` and not after `today` via `models._workdays_between`; when `cal is None` constructs throwaway `models.Board([], [], Path(""))` (taking a baseline) just to call `models.board_calendar`
module: taskboard/views.py
examples: (TC-7614) `silent_wd("2026-12-15", date(2026, 12, 17))` constructs 1 throwaway `Board`

_log_rows
req: LLR-6014.2
in: list projs; GanttAxis ax; object geo; int label_w; int chip_w; int w; object sel; date today; Calendar? cal = None
out: list[str]
func: draws LOG rows and open roadblock lanes using one shared `cal` for all projects in scope
module: taskboard/views.py
examples: (TC-7611) in a lens, foreign roadblock lane uses open board's `cal` (`3wd` instead of `2wd`)

_roadblock_row
req: LLR-6010.1, LLR-6010.2, LLR-6014.2
in: _StageProj sp; Roadblock rb; int width; int owner_w; bool selected; date today; dict people; Calendar? cal = None
out: str
func: formats one OPEN ROADBLOCKS row; computes open age in calendar days `max(0, (today - opened).days)` as `since <wmd> · <age>d` (24 cells at ≥ 180, 22 below 180) and silence via `silent_wd(rb.next, today, cal)`
module: taskboard/views.py
examples: (TC-7600) `e4` on `2026-12-17` → `since Wed Dec 9 · 8d` (`open_age.e4_g3.calendar_days`)

_roadblock_rows
req: LLR-6010.1, LLR-6014.2
in: list projs; int width; object sel; dict rows; int top; date today; dict people; Calendar? cal = None
out: list[str]
func: draws OPEN ROADBLOCKS rule and rows passing one shared `cal` to every `_roadblock_row`
module: taskboard/views.py
examples: (TC-7611) foreign roadblock row receives open board's `cal`

_thread_lines
req: LLR-6012.3, LLR-6014.2
in: list projs; object sel; int width; int height; date today; dict people; Calendar? cal = None
out: list[str]
func: draws THREAD at height ≥ 45; ranks all-resolved fallback by calendar days `(r - o).days` and uses one shared `cal` for silence
module: taskboard/views.py
examples: (TC-7606) `rb-weekend` (3 cal, 1 wd) beats `rb-workweek` (2 cal, 2 wd)

_retro_facts
req: LLR-6012.1, LLR-6012.2
in: Board board; Project project; date today
out: list[tuple[str, str]]
func: builds RETRO summary facts in calendar days (`days blocked in total`, `{held}d`, `{(closed - end).days} days after its plan`)
module: taskboard/views.py
examples: (TC-7604) Campaña Q4 → `3 roadblocks · 13 days blocked in total`, `7d`, `4 days after its plan`

_retro_rows
req: LLR-6012.3
in: Board board; _StageProj sp; int width; int height; object sel; dict rows; int top; date today
out: list[str]
func: draws RETRO facts and roadblock rows with `held {held}d` in calendar days (`(r - o).days`)
module: taskboard/views.py
examples: (TC-7606) Campaña Q4 rows → `held 5d`, `held 7d`, `held 1d`

stage_gantt
req: LLR-6014.2
in: Board board; StageScope scope; object sel; date today; int width; int height; str search_query = ""
out: tuple[Text, dict]
func: computes one `cal = models.board_calendar(board)` and passes it to `_log_rows`, `_roadblock_rows`, and `_thread_lines`, ignoring foreign boards' calendars in a lens
module: taskboard/views.py
examples: (TC-7611) lens frame counts foreign board roadblocks on open board's calendar

_flow_cycle_times
req: LLR-6013.1, LLR-6013.3
in: dict intervals; list[str] phases
out: dict[str, tuple[float|None, int]]
func: counts closed intervals in calendar days `(end.date() - start.date()).days` and computes float midpoint median `(vals[n//2-1] + vals[n//2]) / 2.0`
module: taskboard/views.py
examples: (TC-7607) `[1, 4]` → `2.5`

_flow_format_median
req: LLR-6013.1
in: float median
out: str
func: renders integer as `{int(median)}d` and half-day float as `{median:.1f}d`
module: taskboard/views.py
examples: (TC-7607) `2.5` → `"2.5d"`

render_flow
req: LLR-6013.1, LLR-6013.2
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None
out: Text
func: renders CYCLE, 8-week HEATMAP and THROUGHPUT from `history.read(board.path)`; calls `_flow_cycle_times(intervals, phases)` without board calendar
module: taskboard/views.py
examples: (TC-7607) shipped fixture renders `2d` and `3d`

_ctx_cal
req: LLR-6015.3
in: tuple ctx
out: Calendar?
func: dead defensive fallback `ctx[2] if len(ctx) > 2 else None` although `_entry_ctx` always returns a 3-tuple
module: taskboard/views.py
examples: (TC-7614) `hasattr(views, "_ctx_cal")` is True

present_entries_block
req: LLR-6014.2
in: Board board; iterable project_ids; date today; int width; bool project_suffix = False; int? max_lines = None
out: list[str]
func: builds presentation `R` LOG block using one `models.board_calendar(board)` for every project in `project_ids`
module: taskboard/views.py
examples: (TC-7611) foreign project in lens view 3 uses open board calendar (`3wd`)

present_entries_data
req: LLR-6014.2
in: Board board; iterable project_ids; date today
out: dict[str, list[str]]
func: builds `x` deck entry rows using one `models.board_calendar(board)` for every project in `project_ids`
module: taskboard/views.py
examples: (TC-7611) foreign project in lens `x` deck uses open board calendar (`3wd`)

legend_entries
req: LLR-6013.2, LLR-6015.3
in: str mode; Board board; date? today = None; int width = 96; int height = 30; bool show_archived = False; TeamState? team_state = None; str team_filter = "equipo"; str? selected_id = None; str? gantt_focus = None; str? gantt_previous = None; str kanban_presentation = "grouped"; str kanban_group = "project"; str? kanban_focus = None
out: list[tuple[str, str]]
func: builds view legend rows; in `"flow"` emits `("3.5d", "median days in phase (closed intervals)")`, and in `"gantt"` inlines `" · a milestone class"` literal
module: taskboard/views.py
examples: (TC-7608) `"flow"` legend starts with `"3.5d"`

## Entities

[Data: Origin]
in: NamedTuple
desc: 5-field `NamedTuple(board_id, board_name, board_colour, own, original_id)` in `taskboard/lens.py`

[I/O: history.jsonl]
desc: append-only board history sidecar written by `Board._log_write` after `save()` / `save_atomic()`

[Interface: plan._median]
desc: integer half-up median `xs[k//2]` (odd) / `(xs[k//2-1] + xs[k//2] + 1) // 2` (even) in `taskboard/plan.py`

## Edges

board_calendar ──▶ silent_wd
board_calendar ──▶ stage_gantt
board_calendar ──▶ present_entries_block
board_calendar ──▶ present_entries_data
compose ──▶ LensBoard.__init__
compose ──▶ [Data: Origin]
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
present_entries_block ──▶ _ctx_cal
present_entries_data ──▶ _ctx_cal
