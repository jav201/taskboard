# Code-Wire baseline — incA2 group "views" — the gantt/kanban/chain-map surfaces and legends at base (snapshot 88d4549)

The views half of incA2 (plan finish as a fact), as the code is NOW. `plan_finish_text` (I-3) does not exist at base and appears only in `graph-proto-A2v.cw.md`. Every node has `req: to trace`. Examples are read from the base code against fixture F (TODAY 2026-01-08): P1 Portal (lime, due 2026-01-15), P2 Signals (violet, due 2026-01-08), P3 Refresh (sky, no due), P4 Empty (pink, due 2026-01-20, no dated open task). This stage runs only the lint, so these examples are not executed.

## Nodes

_gantt_span
req: to trace
in: Project project; GanttAxis ax; float progress; int tick
out: list[tuple[str, str]] cells
func: the project span on the fitted axis: FIELD_REACH ash behind today and hue ahead, `◆` on the committed due, `●` (or a pulse glyph) where the work got to, `◂`/`▸` at the off-window edges, the today rule crossing the span; no cap and no dashed run
module: taskboard/views.py
examples: (F) Portal (due `2026-01-15`) at 118 → the `2026-01-15` cell holds `◆`, the cells before it are the span, no cell holds `┤`

_gantt_frame.<locals>.span_row
req: to trace
in: GanttGroup g; bool paged = False
out: str row
func: one project span row: the field is `_gantt_span`'s cells with no text, and the chip column is `gantt_due_chip(g.project.due_date, today, chip_w)` for an open project (blanks when folded); reads board, ax, chip_w, label_w, today, w from the closure
module: taskboard/views.py
examples: (F) Portal at 118 → chip `Jan 15`, field holds no `ends` text

_band_facts
req: to trace
in: KanbanBand band; date today
out: list[tuple] facts
func: the band rule's facts: `▐ `, the band name, `N open`, `· N high ↑`, `· at risk`, and `· project due +Nd`/`due today`/`Nd late` from `_due_fact`; no finish fact
module: taskboard/views.py
examples: (F) Portal band (due `2026-01-15`) → facts carry `project due +7d` and no `ends` fact

render_chainmap
req: to trace
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None
out: Text frame
func: the chain map: per project a band rule whose facts are `N linked`, `M open not linked`, `critical chain` (when any chain task), then the dependency canvas of tiles and wires; no finish fact
module: taskboard/views.py
examples: (F) a band with linked tasks and a chain task → the rule names `N linked` and `critical chain`, no `ends` fact

legend_entries
req: to trace
in: str mode; Board board; date? today = None; int width = 96; int height = 30; bool show_archived = False; TeamState? team_state = None; str team_filter = "equipo"; str? selected_id = None; str? gantt_focus = None; str? gantt_previous = None; str kanban_presentation = "grouped"; str kanban_group = "project"; str? kanban_focus = None
out: list[tuple[str, str]] entries
func: (swatch, meaning) for the marks THIS view draws; the gantt branch re-renders `_gantt_frame` and lists exactly what it drew (span, progress, committed due, today, guides, ruler, selected, milestone, reached, classes, task reach, chain, waits/early, beyond, folded, done)
module: taskboard/views.py
examples: (F) `gantt` at 118x30 → the `◆` "committed due" entry is present; there is no `┤` entry (base draws no cap)

_gantt_legend
req: to trace
in: int width; set[str] drawn; tuple classes = (); bool chain_off = False
out: str row
func: one terse line naming only the marks in `drawn` (selection, milestone, reached, waits/early, chain, progress, committed due, beyond window), shedding entries from the right to fit `width`
module: taskboard/views.py
examples: (F) gantt at 118, `drawn` has `due` → the line names `◆ due`; it names no `┤`

## Edges

_gantt_frame.<locals>.span_row ──▶ _gantt_span
