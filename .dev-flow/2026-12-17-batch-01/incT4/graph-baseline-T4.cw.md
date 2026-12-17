# Code-Wire baseline — incT4 — the slice as the code stands (no lens drawing yet)

The current code in incT4's slice (§7 of `01-requirements.md`): the sixteen functions that exist
today in `views.py` and `app.py`; `_origin_mark` and `_board_name` are new and have no baseline
node. The slice is still the shipped single-board code: `board_chip`/`board_chip_text` draw a
board's name only and pass tab/newline through, the kanban matrix/lanes/priority/horizon
presentations carry no board mark, the gantt and view 3 labels carry no board mark,
`_band_facts` has no board chip, `present_deck_boards` returns one lane for the presented
board, `action_export` builds the view 1/2 key from the passed lane's id, and `render_marks`
still hard-codes the `#` in its head. TODAY Thursday 2026-12-17; values from
`incT4/examples/examples.json` and the current tree.

## Nodes

board_chip
req: HLR-5634, LLR-5634.1, LLR-5634.2, LLR-5638.1
in: tuple[str, str]? label
out: str markup
func: the open board's chip: empty without a label, else `[b #0d1117 on board_hex(colour)] <name cut to 24 cells, escaped> [/] `; a lens label is treated as an ordinary name/colour today, so `"lens"` falls to violet and the 24-cell cut truncates the label text; a board name's tab/newline is passed through unflattened today
module: taskboard/views.py
examples: (TC-6040) label ("Desarrollo", "sky") → markup `[b #0d1117 on #38bdf8] Desarrollo [/] ` (board_colours Desarrollo `#38bdf8`)
examples: (TC-6040) lens label ("# acme · 3 boards · 3 projects", "lens") → markup `[b #0d1117 on #a78bfa] # acme · 3 boards · 3 p… [/] ` (24-cell cut, violet unknown colour)

board_chip_text
req: HLR-5634, LLR-5634.1, LLR-5634.3, LLR-5638.1
in: tuple[str, str]? label
out: Text chip
func: `board_chip` as a Text: empty without a label, else ` <name cut to 24 cells> ` bold `#0d1117 on board_hex(colour)` then one appended space; a lens label is cut to 24 cells and uses the violet fallback today; a board name's tab/newline is passed through unflattened today
module: taskboard/views.py
examples: (TC-6040) label ("Desarrollo", "sky") → plain ` Desarrollo  `, style `bold #0d1117 on #38bdf8`
examples: (TC-6043) lens label ("# acme · 3 boards · 3 projects", "lens") → plain ` # acme · 3 boards · 3 p…  ` (no lens chip yet)

_gantt_group_label
req: HLR-5632, LLR-5632.1, LLR-5632.2, LLR-5637.1
in: GanttGroup g; int label_w; bool paged = False
out: str label
func: the shipped span-row label: `▾`/`▸` in the project colour, the project name bold and escaped, then the available facts `N open`/`N`, `▲n`, `✓n`, shedding `✓n` then `▲n` then `N`, padded to `label_w` cells; no board mark
module: taskboard/views.py
examples: (TC-6036) Portal Acme group at label_w `30` (no lens) → label `▾ Portal Acme              ✓1` (no `▌` before `▾`)
examples: (AT-5637) no-lens fixture at 196 → the shipped span label stays as in the goldens (no marker)

_gantt_frame
req: HLR-5632, LLR-5632.1, LLR-5632.2
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None; int tick = 0; str? focus = None; str? previous = None; str? pinned_id = None; bool done_rows = False
out: tuple(list[str] lines, set[str] drawn, list groups, GanttAxis ax)
func: renders the whole fitted gantt frame; `span_row` calls `_gantt_group_label(g, label_w, paged)` without any lens board, so a lens's span rows carry no board mark today
module: taskboard/views.py
examples: (TC-6036) lens # acme at 196 → a span row starts `▾ Portal Acme` (no `▌`), the marker is LLR-5632.1's change
examples: (AT-5637) no lens at 196 → shipped gantt frame unchanged (goldens)

_band_facts
req: HLR-5631, LLR-5631.1, LLR-5631.2, LLR-5631.3, LLR-5631.4, LLR-5631.5, LLR-5637.1
in: KanbanBand band; date today; Board board; str finish = ""
out: list[tuple] facts
func: the band's shipped facts: `▐ ` and the project name in its hue, `  N open`, ` · n high ↑`, ` · at risk`, the passed `finish`, and ` · project <due fact>`; no board chip for a lens project band today
module: taskboard/views.py
examples: (TC-6031) lens # acme, Portal Acme band at 196 → the band line starts `▐ Portal Acme  4 open · 1 high ↑ · ends Jan 6 · no due` (no board chip)
examples: (TC-6035) high band at 196 → `── high  2 open · 2 projects ─────────────────────────────┼───────────────────────────────────────┼──────────────────────────────────────────┼─────────────────────────────────────┼────────────────` (`kanban[196].high_band`), no chip

_all_label
req: HLR-5633, LLR-5633.1, LLR-5633.2, LLR-5637.1
in: Project p; list[Task] ts; _PresentGeo g; bool on; str caret
out: str label
func: the shipped view 3 project label: `⟦`/caret, ` ■ `, name in the project colour, facts `N open`/`N`, `▲n`, due word shed first then the open count while the late count stays longest, padded to `g.label_w`; no board mark and no `label_w - 1`
module: taskboard/views.py
examples: (TC-6039) SHED board, 30-cell label → `⟦ ■ Acme Web 1 open ▲1 no due` (`present_label_shed.no_marker`; no marker, due word kept)
examples: (TC-6038) lens # acme, Portal Acme at 196 → `⟦ ■ Portal Acme 4 open no due` (no `▌` before `⟦`)

_all_head_row
req: HLR-5633, LLR-5633.1, LLR-5633.2
in: Board board; Project p; list[Task] ts; _PresentGeo g; bool on; bool folded
out: str row
func: one view 3 project head row: `_all_label(p, ts, g, on, ▸/▾)` + field + chip padded to `g.width`; calls `_all_label` without a lens, so no board mark today
module: taskboard/views.py
examples: (TC-6038) lens # acme at 196 → the Portal Acme head row's label is `⟦ ■ Portal Acme 4 open no due` (no `▌`)

present_deck_boards
req: HLR-5636, LLR-5636.1, LLR-5636.2, LLR-5636.3, LLR-5636.4, LLR-5636.5, LLR-5636.6, LLR-5637.1
in: tuple(str? bid, str name, str colour, Board board) lane; str? project_id
out: list[tuple] lanes
func: returns ONE shallow proxy lane `(bid, name, colour, proxy)` for the presented board: view 1/2 holds the presented project (first visible fallback), view 3 every shown project in `present_order`, with each shown task copied and its urls emptied; never splits a lens into origin-board lanes
module: taskboard/views.py
examples: (TC-6047) lens # acme view 3 (`project_id` None) → one lane `dev/Desarrollo/sky` with `3` projects and `11` tasks (not three origin lanes)
examples: (TC-6050) lens view 1/2 project `p-portal` → one lane `dev/Desarrollo/sky` with `1` project and `5` tasks
examples: (AT-5637) no lens → the single-board deck path unchanged (goldens)

PresentScreen.action_export
req: HLR-5636, LLR-5636.1, LLR-5636.2, LLR-5636.4, LLR-5639.3
in: PresentScreen self
out: None
func: `x`: narrow refusal; `lane = self._deck_lane()`; `boards = present_deck_boards(lane, pid)`; view 1/2 key `f"{lane[0] if lane[0] is not None else '#0'}:{project.id}"` using the PASSED lane's id (not a returned origin lane); view 3 key None; writes `report_deck.render(report_html.extract(...))` to `Path(self._board.path).parent / "reports" / present_name(...)` through `_write_report`
module: taskboard/app.py
examples: (TC-6047) lens view 3 → writes `present-2026-12-17.html` (`present_headers.file_view3`)
examples: (TC-6047) lens view 1/2 Portal Acme → writes `present-portal-acme-2026-12-17.html` (`present_headers.file_view12`)
examples: (TC-6050) lens view 1/2 a foreign project (`com:c-acme`/`com:t-renov`) → the key would use the passed open-board lane id (not the origin board lane), the defect LLR-5636.1/.4 fixes

_kanban_matrix
req: HLR-5631, LLR-5631.6
in: Board board; bool show_archived; str? selected_id; date today; int w; int height; dict? line_map
out: list[str] lines
func: renders the matrix: each project row `▐ <name>` in the project colour, no board mark and `origin` not read today
module: taskboard/views.py
examples: (TC-6064) lens # acme at 196 → rows start `▐ Portal Acme`, `▐ Contrato A…`, `▐ Soporte Ac…` (no `▌` board mark)

_kanban_lanes
req: HLR-5631, LLR-5631.7, LLR-5631.8
in: Board board; bool show_archived; str? selected_id; date today; int w; int height; dict? line_map; str sort = "project"; str group = "project"; bool collapsed = False; str? focus = None
out: list[str] lines
func: renders lanes: project lane labels `▐ <NAME>` in the project colour and cards via `card_cell`; no board mark on lane labels or cards, and `origin` not read today
module: taskboard/views.py
examples: (TC-6065) lens # acme, group project at 196 → lane labels start `▐ PORTAL ACME    │` (no `▌`)
examples: (TC-6066) lens # acme, group priority/horizon → cards carry no `▌` board mark today

_kanban_grouped
req: HLR-5631, LLR-5631.8
in: Board board; bool show_archived; str? selected_id; date today; int w; int height; dict? line_map; str sort = "project"; str group = "project"; bool collapsed = False; str? focus = None
out: tuple(list[str] lines, int pinned)
func: renders the grouped kanban; with group priority/horizon `kanban_plan` sets `project=None` and cards are drawn by `_kanban_cell` without any board mark today
module: taskboard/views.py
examples: (TC-6066) lens # acme, group priority at 196 → card rows start `▊ !! Login con SSO` (no `▌`)

_kanban_cell
req: HLR-5631, LLR-5631.8
in: list[Task] cards; Board board; int wc; str? selected_id; date today; dict marks; dict? tags = None
out: list[tuple[str, str | None]] rows
func: one band's cards per column via `kanban_card`, no per-card board mark today
module: taskboard/views.py
examples: (TC-6066) lens # acme group priority → each card row starts with the priority badge/spine, no `▌`

kanban_card
req: HLR-5631, LLR-5631.8
in: Task task; Board board; int wc; bool selected; date today; dict? marks = None; tuple? tag = None
out: tuple[str, str] rows
func: two rows of exactly `wc` cells: `spine1 + " " + badge + title`, no origin board mark today
module: taskboard/views.py
examples: (TC-6066) lens # acme → row 1 starts `▊ !! Login con SSO`, no `▌`

card_cell
req: HLR-5631, LLR-5631.8
in: Task task; Board board; int wc; bool selected; str prefix = ""; str prefix_color = "mut"; bool allow_priority = True; date? today = None; dict? marks = None; bool readonly = False; bool badge = False; int title_floor = 0
out: str card
func: one width-exact card line with the passed `prefix`; no origin board mark slot today
module: taskboard/views.py
examples: (TC-6066) lens # acme lanes → card lines carry `▊ ` in the project colour, no `▌` board mark

render_marks
req: HLR-5639, LLR-5639.4
in: Directory directory; int sel; int w; int h; dict? counts = None
out: Text
func: the marks manager's frame; its head row hard-codes `# Milestone classes  · every board · marks.json` today (the defect R-E3-3 fixes to `% Milestone classes`)
module: taskboard/views.py
examples: (TC-6063) at 118 → first row `# Milestone classes  · every board · marks.json` today, `%` is the fix

## Entities

[Data: views.HEX]
desc: the static palette in `views.py` (`frame`, `mut`, `dim`, `ink`, `accent`, `violet`, project colours, …); it has no `lens-chip` or `chip-<colour>` tone today, and `c()` indexes it directly by a key

[Data: Board.label]
in: tuple[str, str]?
desc: the open board's label; `board_chip` and `board_chip_text` draw it in the head rows and key line, and `PresentScreen._hint` calls `board_chip_text`

## Edges

_gantt_frame ──▶ _gantt_group_label
_all_head_row ──▶ _all_label
PresentScreen.action_export ──▶ present_deck_boards
[Data: Board.label] ──▶ board_chip
[Data: Board.label] ──▶ board_chip_text
_kanban_grouped ──▶ _kanban_cell
_kanban_cell ──▶ kanban_card
_kanban_lanes ──▶ card_cell
[Data: views.HEX] ──▶ board_chip
[Data: views.HEX] ──▶ board_chip_text
