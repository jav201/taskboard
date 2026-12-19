# Code-Wire prototype — incR3b (report_html.py, report_workspace.py) — the H section and the «Closed projects» table

Only the differences from `graph-baseline-R3b.cw.md`, plus the new nodes the slice adds. TODAY
Friday 2026-12-18. Every value is read from `incR3b/examples/examples.json` (the run uses R2's
integrated engine on R2's fixture and R3a's script in memory; a value in parentheses is that run's,
the key wins). R3b imports R3a's pure names (`[Interface: R3a exports]`) and re-implements none
(R-E3-B9-17, E3-R3-8); no node takes a `Calendar` to count with — the chart reads R2's
`StageRow.size_end` (R-E3-B9-19). Every board string reaches HTML only through
`esc(_plain_line(…))` inside constant tags; the part travels only in the data element
(LLR-3102.1 as amended).

## Nodes

extract
req: LLR-5984.1, LLR-5984.2, LLR-5984.3, LLR-5984.4, LLR-5984.5, LLR-5984.7
in: list boards; dict people; dict marks; date today; str? project = None; bool postmortem = True
out: dict d
func: CHANGED: the top key `postmortem` = `postmortem_part(...)` for the scope when `postmortem` is True, else `None` with no history read (E3-R3-14); everything else unchanged
module: taskboard/report_html.py
examples: (TC-7469) the report fixture → `postmortem` `None`, top keys TC-3101's plus `top_keys_added`
examples: (TC-7470) R2's fixture, project `dev:p-acme` → kind «project», `html` starting `<h2>` with `html.p-acme.h2`
examples: (TC-7493) R2's fixture, all scope, `postmortem=False` → `None`, read spy `0`

postmortem_part
req: LLR-5984.2, LLR-5984.3, LLR-5984.4, LLR-5984.5, LLR-5984.6
in: list boards; date today; str? project
out: dict? part
func: NEW: per board at most one `history.read(path, every_kind=True)` and its calendar; one project with a stage → `{"kind": "project", "project": key, "html": section_html(pm, …)}`; all scope → `{"kind": "closed", "rows": [{"project": key, "html": closed_row_html(pm, …)}]}` for every completed or cancelled project with a stage, archived included, newest end first, or None; the compile AND the build of each project guarded: a raise → that part's paragraph `imported_copy.refuse_failed` (E3-R3-15)
module: taskboard/report_html.py
examples: (TC-7472) R2's fixture, all scope → rows `closed_projects[*].project` (Acme, Campaña Globex, App móvil); a stageless completed project → no row (`variants.stageless_completed_rows`)
examples: (TC-7473) two boards, three closed projects → `2` reads, `3` compiles
examples: (TC-7474) `closed_row_html` raising for `p-app` → its row `copy_examples.refuse_failed_value`, the two others whole

section_html
req: LLR-5985.1, LLR-5985.2, LLR-5985.3, LLR-5985.4, LLR-5985.5, LLR-5985.6
in: Postmortem pm; Board board; str hue; date today; str codes
out: str html
func: NEW: the section's inner HTML: the `<h2>` by the end basis and the sub-line, the six tiles from R2's `Summary` (through R3a's `num` / `sgn`; `copy.tile_not_started` for a not-started project), `_chart_svg`, the key, the stages table (R3a's `per_stage`), the owners' bars and `_weeks_svg`, the roadblocks table (R3a's `owner_label`), the slips table (R3a's `slip_name`), the added table, the phase bars and the lead row, R2's notes as `pm-missing`; every board string `esc(_plain_line(...))`, constant tags only
module: taskboard/report_html.py
examples: (TC-7475) Acme → `html.p-acme.h2`, `html.p-acme.sub`; App móvil → `html.p-app.h2` («… completed — last activity Mon Sep 7, 2026»)
examples: (TC-7476) Initech not started → `variants.unstarted_initech_tiles` («not started», «plan 29 wd»)
examples: (TC-7478) Acme → the tables' cells `html.p-acme.stage_rows`, `rb_rows`, `slip_rows`, `added_rows`
examples: (TC-7480) the hostile project → `hostile.fields` as text, no `on*` attribute, no comment, tags within `hostile.constant_tags`

closed_row_html
req: LLR-5986.1
in: Postmortem pm; str board_name
out: str html
func: NEW: one `<tr>` of the closed head's cells from the summary: name, board, the closed cell by the end basis (`<Mon D>`, `last activity <Mon D>`, `unknown`), `<planned> → <actual>` (R3a's `num`), delta (`sgn`), `<roadblocks> · <days open> wd open`, days silent, slips; no task text
module: taskboard/report_html.py
examples: (TC-7481) Acme → `closed_projects[0]` («Portal Acme», «Desarrollo», «Dec 11», «51 → 68», «+17», «4 · 26 wd open», `14`, `14`); App móvil → «last activity Sep 7»

_chart_svg
req: LLR-5985.3
in: Postmortem pm; str hue; date today
out: str svg
func: NEW: one inline SVG on the day scale of R3a's `axis_span` (no calendar): a row per stage (plan dashed, actual in the hue through R2's `size_end`, `--soon` past it), a row per roadblock up to `copy.chart_cap` (open line, silent spans, follow-up dots, ✓)
module: taskboard/report_html.py
examples: (TC-7477) Acme → `html.p-acme.chart` (`5` stage rows, `4` roadblock rows, size ends `2026-09-18` …); the hostile project → `50` roadblock rows

## Entities

[Interface: R3a exports]
desc: used, unchanged: `axis_span`, `per_stage`, `num`, `sgn`, `owner_label`, `slip_name`, `baseline`, `stage_names`, `task_stage`, `COPY` (`imported_copy`), `SCOPE_WORDS`, `KIND_LABEL`, `ROW_CAP`

[Interface: workspace page]
desc: CHANGED (`report_workspace.py`): `SHELL` gains `<section id="s-postmortem" hidden></section>` before `s-gantt`; the script's `SECTIONS` starts with `postmortem` when `DATA.postmortem` is not null (the hash whitelist follows); a `renderPostmortem` sets the section from `DATA.postmortem` — a project part's `html` as its content; a closed part as the constant heading «Closed projects», the constant table head and the `html` of each row `closedKept(view)` keeps (its project in `view.p`), on the page and in print (R-E3-B9-18); `reduce()` writes `postmortem`: a project part only when `view.sec` has `postmortem` and `notes`, `activeKinds(view)` ⊆ {projects}, its project is in `view.p` and `applyFilters` keeps every task of that project, else null; a closed part's rows `closedKept(view)`, their projects added to the file's `projects` (counts over kept tasks) and to its whitelist so the file opens on the same rows, or null with none (E3-R3-1); the `pm-` CSS classes (light and dark from the page's variables); the docstring's exception names the part's `html`

[I/O: history.jsonl]
desc: read once per board per extraction by `postmortem_part`; never when `postmortem=False`

## Edges

extract ──▶ postmortem_part
postmortem_part ──▶ read
postmortem_part ──▶ compile_postmortem
postmortem_part ──▶ board_calendar
postmortem_part ──▶ section_html
postmortem_part ──▶ closed_row_html
section_html ──▶ _chart_svg
section_html ──▶ esc
section_html ──▶ staged_calendar
closed_row_html ──▶ esc
[Interface: R3a exports] ──▶ section_html
[Interface: R3a exports] ──▶ closed_row_html
[Interface: R3a exports] ──▶ _chart_svg
[I/O: history.jsonl] ──▶ postmortem_part
write_reports ──▶ render
render ──▶ embed_json
render ──▶ [Interface: workspace page]
