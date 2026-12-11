# Code-Wire prototype — incB1 — the `ends` fact is shed first; the kanban due is not repeated

Only the differences from `graph-baseline-B1.cw.md` (`cb239a1`). Four nodes change; no node is new.
Fixtures:
- `multi_board_fixture` (TODAY 2026-10-20): Retail RAG, finish Nov 1 on its due Nov 1, milestone
  `Pilot sign-off` Nov 1.
- `kg_board` (TODAY 2026-09-30, `kg_board.TODAY`; E5-B1-1): the chain-map bands.
- Fixture F of incA2 (TODAY 2026-01-08): Portal, Signals, Refresh, P4.

Examples are the requirement thresholds (TC ids), never invented.

## Nodes

_band_facts
req: LLR-5101.3, LLR-5102.1, LLR-5102.2, LLR-5102.3, LLR-5102.4
in: KanbanBand band; date today; Board board; str finish = ""
out: list[tuple] facts
func: CHANGED. It gains `finish`: the plan-finish text the caller decided to draw, `""` for none. It no longer calls `project_end`. It returns the base facts, with ` · <finish>` (`mut`) at its base place (after `at risk`, before `project …`) when `finish` is not empty. The ` · project <due fact>` is appended when the project has a readable due, except when `finish` ends with ` · on the due` and the due is today or later (R-E1-2).
module: taskboard/views.py
examples: (TC-5211) Retail RAG at 196, finish `ends Nov 1 · on the due` → no `project due` fact; a copy whose due is today → no `due today` fact
examples: (TC-5212) Retail RAG with TODAY 2026-11-04 → `ends Nov 1 · on the due` and `project 3d late`
examples: (TC-5213) finish `""` → `project due +12d` present
examples: (TC-5214) fixture F Portal, finish `ends Jan 12 · 3d spare` → its `project due …` fact kept
examples: (TC-5203) the finish fact sits after `at risk` and before `project …`, as on base

band_rule_facts
req: LLR-5101.1, LLR-5101.3, LLR-5101.4, LLR-5101.5
in: Board board; KanbanBand band; date today; bool show_archived; int w
out: tuple[list[tuple], bool] facts_and_diamond
func: CHANGED. For a project band it computes `finish = plan_finish_text(project_end(board, p.id), parse_iso(p.due_date))`. It lays two candidates: `_band_facts(band, today, board)` with its milestone run (the bare candidate), and, when `finish` is not empty, `_band_facts(band, today, board, finish)` with its own run (the finish candidate). Each run comes from `band_milestone_facts` with room = `w` - the candidate's width - 6. It returns the finish candidate only when its run equals the bare candidate's run and its total width (facts + ` ── ` + run) is at most `w`. Otherwise it returns the bare candidate. A band with no project returns `_band_facts(band, today, board)` and False, as on base. The `?` legend's `carries a ◆` flag reads the returned run, so it follows (law K-1).
module: taskboard/views.py
examples: (TC-5201) Retail RAG at 80 and 118 → the bare candidate: `◆ Nov 1 Pilot sign-off` drawn, no `ends`; fixture F at 196 → every project band draws its finish candidate
examples: (TC-5205) fixture F at 196 → the frames equal `cb239a1`
examples: (TC-5204) every band line, drawn by `_band_rule`, is exactly `w` cells at 80, 118 and 196

_chainmap_band_rule
req: LLR-5101.2, LLR-5101.3, LLR-5101.4, LLR-5101.5
in: Project pr; list[str] facts; str switch; int width; str finish = ""
out: str row
func: CHANGED. It gains `finish` (the plain plan-finish text, `""` for none). When `finish` is not empty and the row fits with `c(finish, "mut")` at index 0 and every other fact kept, it draws that row. Otherwise it lays `facts` alone, popping from the right while too wide, as on base. The row is exactly `width` cells either way.
module: taskboard/views.py
examples: (TC-5202) `kg_board` at 118 → Mobile App and Data Warehouse keep `N open not linked`, no `ends`; at 80 → Website Redesign and API Platform keep it, no `ends`; at 196 → every band draws `ends …`
examples: (TC-5205) `kg_board` at 196 → the rows equal `cb239a1`

render_chainmap
req: LLR-5101.2, LLR-5101.3
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None
out: Text frame
func: CHANGED. The finish text is no longer inserted into `facts`; it is passed as `_chainmap_band_rule(pr, facts, switch, w, finish=finish_text)`. The bare-project rows (`no links`) are unchanged.
module: taskboard/views.py
examples: (TC-5203) fixture F at 196 → Portal's `ends Jan 12 · 3d spare` right after the name, at the base offset

## Edges

band_rule_facts ──▶ plan_finish_text
band_rule_facts ──▶ project_end
render_chainmap ──▶ plan_finish_text
