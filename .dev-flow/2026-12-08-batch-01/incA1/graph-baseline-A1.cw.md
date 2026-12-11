# Code-Wire baseline — Inc A1 — the performance floor at 2050ec4

The six units incA1 touches, as they are at base 2050ec4 (branch feat/ux-a-batch1): the 1 s tick still re-renders the gantt and lanes every second, both render sites pass the advancing tick, the board widget inherits Textual's link tracking and drag selection, and the row measurement parses markup fresh on every composed row. No design here: only what the code does now; every node has `req: to trace`. Example sources are the current behaviour read from the code at base (the idle-repaint figure is COMMISSION.md's in-process probe). The negative controls of 01-requirements.md each name the base behaviour one changed node removes.

## Nodes

BoardView
req: to trace
in: none
out: None
func: the #board widget (a Static); on_resize calls the app's refresh_view (untouched by A1). Inherits Textual's auto_links = True (link tracking repaints on hover) and ALLOW_SELECT = True (a drag selects text)
module: taskboard/app.py
examples: (base) the board inherits auto_links `True` and ALLOW_SELECT `True`: a cross-span pointer move fires a repaint, a drag posts `Selected` (the two costs A1 removes)

TaskboardApp._tick
req: to trace
in: none
out: None
func: the app's single 1 s tick: updates the ribbon clock (if a #ribbon is mounted), increments _tick_n, renews presence when the 30th tick finds the marker gone, and on the gantt or swimlanes view re-renders the whole board through _repaint_flow
module: taskboard/app.py
modify: [Data: TaskboardApp._tick_n] (replace); [Data: TaskboardApp._presence] (replace)
examples: (base) one tick on the gantt → Ribbon.update_clock once, `_tick_n` incremented, and `_repaint_flow()` runs (a whole-board render — the measured 52–122 ms/s idle repaint)

TaskboardApp._repaint_flow
req: to trace
in: none
out: None
func: re-renders the board content at the current tick without re-selecting or scrolling, so the gantt flow animates; rebuilds _line_map and calls render_view with tick=self._tick_n
module: taskboard/app.py
modify: [Data: TaskboardApp._line_map] (replace)
examples: (base) called from `_tick` → `render_view` once with tick = `_tick_n` (the gantt packet and the lanes today-rule advance every second)

TaskboardApp.refresh_view
req: to trace
in: none
out: None
func: the key-driven refresh: validates focus, selects first, tracks the gantt group, then renders the board through render_view with tick=self._tick_n — a key or resize after idle ticks advances the flow packet and today-rule; rebuilds _line_map, scrolls the selection into view and heals it
module: taskboard/app.py
modify: [Data: TaskboardApp._line_map] (replace)
examples: (base) a key refresh after `_tick_n` advanced → `render_view` receives tick = `_tick_n` (the packet jumps forward on the next key)

_strip
req: to trace
in: str markup
out: str plain
func: the visible text of a markup row — rich's own parse (Text.from_markup with emoji=False), never a regex; returns the raw markup unchanged when the parse raises
module: taskboard/views.py
examples: (base) `[bold]Store[/bold] :bug:` → `Store :bug:` (markup stripped, the :bug: shortcode kept literal by emoji=False)

_pad
req: to trace
in: str markup; int width
out: str row
func: pads a composed row out to `width` visible cells, measuring the row as vis(_strip(markup)) — the row measurement A1 memoizes; never truncates
module: taskboard/views.py
examples: (base) `_pad("[bold]x[/bold]", 4)` → `[bold]x[/bold]   ` (the stripped `x` is 1 cell, 3 spaces added)

## Entities

[Data: TaskboardApp._tick_n]
in: int
desc: the app's tick counter, incremented once per tick; read by _repaint_flow and refresh_view as the renderers' tick value

[Data: TaskboardApp._presence]
in: Path | None
desc: this window's presence marker of the open board; renewed (announce) when the 30th tick finds renew() falsy

[Data: TaskboardApp._line_map]
in: dict[str, int]
desc: the row→line map of the last board render, rebuilt by _repaint_flow and refresh_view, read by the selection heal

[Data: BoardView.auto_links]
in: bool
desc: Textual's link tracking, True at base; a pointer hover over a link repaints the board

[Data: BoardView.ALLOW_SELECT]
in: bool
desc: Textual's drag selection, True at base; a drag selects board text

[Outside: 1 s tick]
desc: the app's single interval (TICK_SECONDS = 1.0), armed at app.py:2596; fires _tick

[Outside: key-driven refresh]
desc: refresh_view run from a key binding, on_resize or a board change

## Edges

[Outside: 1 s tick] ──▶ TaskboardApp._tick
[Outside: key-driven refresh] ──▶ TaskboardApp.refresh_view
TaskboardApp._tick ──▶ TaskboardApp._repaint_flow
when: self.view_mode in ("gantt", "swimlanes")
TaskboardApp._tick ──▶ [Data: TaskboardApp._tick_n]
TaskboardApp._tick ──▶ [Data: TaskboardApp._presence]
[Data: TaskboardApp._tick_n] ──▶ TaskboardApp._repaint_flow
[Data: TaskboardApp._tick_n] ──▶ TaskboardApp.refresh_view
_pad ──▶ _strip
