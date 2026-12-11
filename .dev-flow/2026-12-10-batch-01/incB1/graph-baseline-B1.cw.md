# Code-Wire baseline — incB1 — the kanban and chain-map band rules at `cb239a1`

The code in scope as it stands on `cb239a1` (after batch 2026-12-08-batch-01). Read from
`taskboard/views.py`; nodes carried from `incA2/graph-proto-A2v.cw.md` where unchanged since.

## Nodes

_band_facts
req: LLR-5014.1, LLR-5014.3
in: KanbanBand band; date today; Board board
out: list[tuple] facts
func: the band's facts left to right — `▐ `, the name (bold), `  N open`, ` · N high ↑` when any, ` · at risk` when the project is at risk, ` · ends <Mon> <D> · <gap>` when the project has a plan finish, ` · project <due fact>` when the project has a readable due
module: taskboard/views.py
examples: (TC-5161) fixture F, Portal → `… · ends Jan 12 · 3d spare · project due +7d`

band_rule_facts
req: LLR-303.1, LLR-603.2, LLR-5014.3
in: Board board; KanbanBand band; date today; bool show_archived; int w
out: tuple[list[tuple], bool] facts_and_diamond
func: `_band_facts`, then for a project band its milestone run laid into `room = w - len(facts) - 6` by `band_milestone_facts`; returns the facts plus ` ── ` and the run, and whether a `◆` is drawn; the `?` legend reads the same seat (law K-1)
module: taskboard/views.py
examples: (R-E5-8) `multi_board_fixture` Retail RAG at 80 and 118 → `ends Nov 1 · on the due · project due +12d`, the `◆ Nov 1 Pilot sign-off` run shed

_chainmap_band_rule
req: LLR-801.1, LLR-5014.3
in: Project pr; list[str] facts; str switch; int width
out: str row
func: `─▌Name  facts ─── switch ─`, exactly `width` cells; facts joined by ` · `, popped from the right while the row is too wide
module: taskboard/views.py
examples: (R-E5-8) `kg_board` at 118 → Mobile App and Data Warehouse lose `N open not linked`

render_chainmap
req: LLR-801.1, LLR-5014.2
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None
out: Text frame
func: per linked project, facts `N linked`, `critical chain` (index 1, when on the chain), `N open not linked` (when any); the finish text inserted at index 0 when there is one; then `_chainmap_band_rule(pr, facts, switch, w)`
module: taskboard/views.py
examples: (TC-5162) fixture F → Portal band `ends Jan 12 · 3d spare · N linked …`

## Edges

band_rule_facts ──▶ _band_facts
render_chainmap ──▶ _chainmap_band_rule
