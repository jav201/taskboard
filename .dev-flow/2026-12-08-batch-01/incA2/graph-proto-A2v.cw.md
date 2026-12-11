# Code-Wire prototype — incA2 group "views" — plan_finish_text (I-3), _place_finish (I-5), the span-row field, the `┤` cap, the band facts, the legends

Only the differences from `graph-baseline-A2v.cw.md` (88d4549). This group adds `plan_finish_text` (I-3) and `_place_finish` (I-5), and changes six nodes. Fixture F (TODAY 2026-01-08): P1 Portal (lime, due 2026-01-15, finish 2026-01-12, gap +3), P2 Signals (violet, due 2026-01-08, finish 2026-01-11, gap -3), P3 Refresh (sky, no due, finish 2026-01-10), P4 Empty (pink, due 2026-01-20, no dated open task, no finish). Examples are the requirement thresholds (TC ids), never invented. `project_end` (I-1) is the models group's node; this group reads it through the pinned interface. The toast's date form `<Mon> <D>` / `no due` is `models._md` in the app group (no `views` helper import; the app group owns that seam).

## Nodes

plan_finish_text
req: LLR-5012.2, LLR-5012.4, LLR-5012.5, LLR-5014.1, LLR-5014.2, LLR-5016.4
in: date? end; date? due
out: str text
func: NEW, pure (I-3): `''` when end is None; else `ends <Mon> <D>` (`_md`, no leading zero) plus the gap clause — ` · <N>d spare` when due is after end, ` · ▲<N>d over` when due is before end, ` · on the due` when equal, ` · no due` when due is None (calendar days, R-A2-6). No `today` parameter. The words `forecast` and `predicted` never appear. Shared by the gantt field, the kanban band and the chain-map band
module: taskboard/views.py
examples: (TC-5142) end `2026-01-03`, due None → `ends Jan 3 · no due`; end `2026-01-08` → `ends Jan 8 · no due`; end `2026-01-12` → `ends Jan 12 · no due` (the date form, no leading zero)
examples: (TC-5144) end `2026-01-12`, due `2026-01-15` → `ends Jan 12 · 3d spare`; end `2026-01-11`, due `2026-01-08` → `ends Jan 11 · ▲3d over`; end `2026-01-12`, due `2026-01-12` → `ends Jan 12 · on the due`
examples: (TC-5145) end `2026-01-10`, due None → `ends Jan 10 · no due`
examples: (TC-5161) Portal → `ends Jan 12 · 3d spare`; (TC-5162) Refresh → `ends Jan 10 · no due`
examples: (TC-5184) the text `ends Jan 12 · 3d spare` holds no `forecast`/`predicted`

_place_finish
req: LLR-5012.6
in: list[tuple[str, str]] cells; str text; int? cap_c; int? diamond_c; int tc; int field_w
out: list[tuple[str, str]] cells
func: NEW, pure (I-5): place `text` one glyph per cell starting two cells right of the rightmost of `cap_c` and `diamond_c` (a `None` counts as absent), shedding the gap clause then the text when it would not end before the field's last cell or would cover the today-rule cell or a non-blank cell; no text (the cap stays) when `ends <Mon> <D>` still does not fit, and no text when the finish is outside the window (`cap_c` None); the text is generated from dates only, one glyph per cell — never a `run:` tone writer (SEC-9)
module: taskboard/views.py
examples: (TC-5146) F at 118 and 80 → Portal text at cells 28..49 (cap 20, ◆ 26, today 12), Signals from cell 20 (cap 18, ◆ 12 = today), Refresh from cell 18 (cap 16); no line exceeds the field
examples: (TC-5154) finish off the window → no text

_gantt_frame.<locals>.span_row
req: LLR-5012.1, LLR-5012.3, LLR-5012.7
in: GanttGroup g; bool paged = False
out: str row
func: CHANGED: the field text is `plan_finish_text(project_end(board, g.project.id), parse_iso(g.project.due_date))`, placed by `_place_finish(cells, text, cap_c, diamond_c, tc, field_w)` (I-5); the chip stays `gantt_due_chip(…)`; the finish is passed into `_gantt_span` (only this seat passes it)
module: taskboard/views.py
examples: (TC-5141) F at 118 → Portal field `ends Jan 12 · 3d spare` at cells 28..49, chip `Jan 15`; Signals field `ends Jan 11 · ▲3d over` from cell 20; Refresh field `ends Jan 10 · no due` from cell 18
examples: (TC-5143) F → P4 Empty field has no `ends` text and no cap
examples: (TC-5146) F at 118 and 80 → Portal text at cells 28..49 (cap 20, ◆ 26, today 12), Signals from cell 20 (cap 18, ◆ 12 = today), Refresh from cell 18 (cap 16), no line exceeds the field; (TC-5154) finish off the window → no `┤` and no field text
examples: (TC-5147) F at 118 and 80 → `cell_len` of each `render_gantt(…).plain` line == width

_gantt_span
req: LLR-5013.1, LLR-5013.2, LLR-5013.3, LLR-5013.4
in: Project project; GanttAxis ax; float progress; int tick; date? finish = None
out: list[tuple[str, str]] cells
func: CHANGED: gains `finish` (`date | None = None`); only the board gantt's `span_row` passes it, the presentation seats (`_present_span_row`, `_all_head_row`, `_all_echo_span`) and the direct test call keep today's output (presentation out of scope); draws the `┤` cap in the project hue at the finish cell when it is in the window, written before the shipped `◆` line (`cells[c1] = ("◆", project.color)`, NOT edited), so a `◆` on the same cell overwrites the cap (R-E2-5 by construction); no dashed run; the `◆` stays at the committed due and the span/`●` are as at base
module: taskboard/views.py
examples: (TC-5151) F at 118 → `┤` at Portal's `2026-01-12` cell and Signals' `2026-01-11` cell
examples: (TC-5152) F → Signals: `◆` at `2026-01-08` left of `┤` at `2026-01-11`, no dashed cell between; Portal draws none
examples: (TC-5153) F → `◆` at Portal's `2026-01-15` and Signals' `2026-01-08` (on a cell shared with the progress dot `●`, the dot wins — base precedence, R-E4-5); `┤` at the finish cells
examples: (TC-5154) P4 → no `┤` and no dashed run; a finish off the window → no `┤`

_band_facts
req: LLR-5014.1, LLR-5014.3
in: KanbanBand band; date today; Board board
out: list[tuple] facts
func: CHANGED: gains `board`; when the band has a project with a finish, insert the fact `plan_finish_text(project_end(board, p.id), parse_iso(p.due_date))` right after the count facts (`N open` / `N high ↑` / `at risk`) and before the shipped `project due …` fact (R-E3-7); no `ends` fact when there is no finish (R-A2-2)
module: taskboard/views.py
examples: (TC-5161) kanban grouped by project, F → Portal band `ends Jan 12 · 3d spare`, Signals `ends Jan 11 · ▲3d over`, Refresh `ends Jan 10 · no due`, P4 no `ends` fact
examples: (TC-5163) F at 118 and 80 → each band-rule line `cell_len` == width; at 118 every band shows its `ends` fact whole (the kanban `carries a ◆` legend flag stays true)

render_chainmap
req: LLR-5014.2, LLR-5014.3
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None
out: Text frame
func: CHANGED: insert the fact `plan_finish_text(project_end(board, pr.id), parse_iso(pr.due_date))` right after the band name and before the shipped `N linked` fact (R-E3-7); no `ends` fact when there is no finish
module: taskboard/views.py
examples: (TC-5162) chain map, F → Portal band `ends Jan 12 · 3d spare`; Refresh band `ends Jan 10 · no due`
examples: (TC-5163) F at 118 and 80 → each band-rule line `cell_len` == width

legend_entries
req: LLR-5016.1, LLR-5016.3, LLR-5016.4
in: str mode; Board board; date? today = None; int width = 96; int height = 30; bool show_archived = False; TeamState? team_state = None; str team_filter = "equipo"; str? selected_id = None; str? gantt_focus = None; str? gantt_previous = None; str kanban_presentation = "grouped"; str kanban_group = "project"; str? kanban_focus = None
out: list[tuple[str, str]] entries
func: CHANGED: in the gantt branch, add the `┤` entry — swatch `┤` in `hue` (the legend's single project hue, like the shipped committed-due entry), meaning `the plan finish: where the open dated work ends` — only when the frame drew a cap (`"finish" in drawn`); no dashed-run entry is ever emitted (R-A2-4); the meaning names no `forecast`/`predicted`
module: taskboard/views.py
examples: (TC-5181) F gantt, `?` → the `┤` entry present with the meaning `the plan finish: where the open dated work ends`
examples: (TC-5183) F and a bare board → no entry names a mark the frame does not draw; on a board with no finish the `┤` entry is absent
examples: (TC-5184) the meaning text holds no `forecast`/`predicted`

_gantt_legend
req: LLR-5016.1, LLR-5016.3
in: int width; set[str] drawn; tuple classes = (); bool chain_off = False
out: str row
func: CHANGED: add the terse `┤` entry (`┤` `plan finish`) in `mut` (like its `◆`) to the items, shown only when `"finish" in drawn`; no dashed-run entry (R-A2-4)
module: taskboard/views.py
examples: (TC-5181) F gantt, one spare row → the line names `┤ plan finish`; (TC-5183) a board with no cap → no `┤` name

## Entities

[Interface: plan_finish_text (I-3)]
desc: `plan_finish_text(end, due)` — pure; shared by the gantt field, the kanban band and the chain-map band

[Interface: _place_finish (I-5)]
desc: `_place_finish(cells, text, cap_c, diamond_c, tc, field_w)` — pure; places the gantt field text one glyph per cell, two cells right of the rightmost of the cap and the `◆` (LLR-5012.6)

## Edges

_gantt_frame.<locals>.span_row ──▶ plan_finish_text
_gantt_frame.<locals>.span_row ──▶ _place_finish
_gantt_frame.<locals>.span_row ──▶ _gantt_span
_band_facts ──▶ plan_finish_text
render_chainmap ──▶ plan_finish_text
