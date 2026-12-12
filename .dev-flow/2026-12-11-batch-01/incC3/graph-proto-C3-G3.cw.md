# Code-Wire prototype — incC3 group G3 (views.py) — the gantt code slot and the per-row shading

Only the differences from `graph-baseline-C3.cw.md`. Reads I-C3-1 from group G1. TODAY Friday
2026-12-11; the window and shading columns come from `examples/examples.json` (`gantt_window`
2027-01-18..01-29, `gantt_shading` india_cols `[5, 6, 8]`, board_cols `[0, 5, 6]`).

## Nodes

_gantt_frame
req: LLR-5425.1, LLR-5425.2, LLR-5425.3, LLR-5425.4, LLR-5425.5
in: Board board; bool show_archived; str selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None; int tick = 0; str? focus = None; str? previous = None; str? pinned_id = None; bool done_rows = False
out: tuple(list[str] lines, set[str] drawn, list groups, GanttAxis ax)
func: CHANGED (R-E5-4): the slot condition reads `effective_country(board, t)` (own → project → none, never the board's codes — R-E3-8) over the gantt's task list BEFORE folding and before the window is cut to the screen, so the selection, the fold and the terminal height never toggle the slot (R-E3-10, R-E5-4); the lane stops are read board-wide for the same reason. When at least one such row has an effective country, the 3-cell slot (`<code> ` or `·  `) is prepended and the title `fit` width is reduced by 3 at each of `task_row`'s three title sites (milestone, normal, done), keeping `label_w` and every column position unchanged (R-E3-4); the shared milestone lane row draws no slot (R-E1-29). A row with an effective country passes its own `weekends` (`ax.weekends(task_calendar(board, t))`) to `_gantt_field`; the ruler and the country-less rows keep `ax.weekends(board_calendar(board))`. With no country anywhere the output is byte-identical to base
module: taskboard/views.py
examples: (TC-5641) task A (IN) and task B (no country) → A's title slot reads `IN `, B's reads `·` then two spaces
examples: (TC-5642) a board with no per-step or per-project country → no `·  ` slot, the gantt text equals the base rendering (digest of plain, spans and line map)
examples: (AT-5423) window 2027-01-18..01-29 → an IN task's row shades columns `5, 6, 8`; a board-default row and the ruler shade `0, 5, 6`
examples: (TC-5644) the lanes, agenda, kanban, focus and chain-map views show neither `IN` nor `India`
examples: (TC-5645) a milestone lane with a selected member carrying a country → the lane row's label column equals the no-country one, while the IN task's own row slots `IN `
examples: (TC-5646) 5 projects, the only country task in the last one → every drawn row carries its slot at heights 10 and 40, selection inside and outside that project

_gantt_field
req: LLR-5425.3
in: list[tuple[str, str]] cells; GanttAxis ax; frozenset[int] guides; frozenset[int] weekends = frozenset()
out: str markup
func: CHANGED (callers only): the `weekends` set is now per-row — a country row passes its own non-working columns (from `effective_country(board, t)` → `task_calendar(board, t)`) so a holiday shades only that row; the signature is unchanged
module: taskboard/views.py
examples: (TC-5643) the IN row's field shades its own columns `5, 6, 8`, not the board's `0, 5, 6`

## Edges

_gantt_frame ──▶ task_calendar
_gantt_frame ──▶ effective_country
_gantt_frame ──▶ _gantt_field
