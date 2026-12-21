# Code-Wire baseline — incR3b — the report seams the H section uses, as the code stands (d6d9681 + R2 + R3a)

The code incR3b touches or reuses, as it stands before incR3b: `d6d9681` (`6c7221d` + R0a, R0b and
R1), R2's engine integrated at `713f033`, and R3a landed first (R-E3-B9-17), so R3a's exported
names are the entity `[Interface: R3a exports]` (`incR3a/graph-R3a.cw.md`). The report extraction,
its writer, the workspace page and its script, the deck renderer, the escaping helpers, R1's
reader and the board's calendar. TODAY is Friday 2026-12-18. Every example is read from
`incR3b/examples/examples.json` or from the requirement it names.

The workspace page's script is text inside `report_workspace.py`, not Python: it is the entity
`[Interface: workspace page]`, never a node.

## Nodes

extract
req: LLR-5984.1, LLR-5984.2, LLR-5984.4
in: list boards; dict people; dict marks; date today; str? project = None
out: dict d
func: the one extraction behind both HTML reports: JSON-able facts of the loaded boards (all, or one project key), read-only; top keys `v`, `meta`, `boards`, `projects`, `tasks`, `people`, `marks`; reads no history
module: taskboard/report_html.py
examples: (TC-7469) the report fixture, all scope → top keys TC-3101's `TOP_KEYS` (no `postmortem` today)

write_reports
req: LLR-5984.2
in: dict d; tuple[str, ...] kinds; Path folder; date today
out: list[Path] paths
func: checks, renders and encodes each kind (`workspace`, `deck`) from the dict before the folder or any file is touched, then writes it into `folder`; a bad kind (`ValueError`) or a page UTF-8 cannot encode (a lone surrogate: `UnicodeEncodeError`, E5-B9-10) writes nothing
module: taskboard/report_html.py
examples: (TC-7460) Acme's project dict, kinds `("workspace",)` → one path `tc_7460.file`

esc
req: LLR-5985.6
in: object text
out: str escaped
func: `html.escape(str(text), quote=True)` (`report._e`): `&`, `<`, `>`, `"`, `'` escaped
module: taskboard/report.py
examples: (TC-7480) the hostile slipped title → `hostile.escaped.slipped_task_title`

embed_json
req: LLR-5985.6, LLR-5987.4
in: dict d
out: str json
func: JSON safe inside `<script type="application/json">`: no raw `<`, `>` or `&`
module: taskboard/report_html.py
examples: (TC-7480) a part whose html holds `</script>` → `\u003c/script\u003e`

render
req: LLR-5987.1, LLR-5987.4
in: dict d
out: str page
func: the workspace page: `SHELL` with the CSS, the script and the data element (`embed_json(d)`); the same dict gives the same bytes; the shell carries no board text (LLR-3102.1)
module: taskboard/report_workspace.py
examples: (TC-7486) the report fixture → no «Storefront relaunch» outside the data element

render_deck
req: LLR-5987.5
in: dict d
out: str page
func: the deck (`report_deck.render`): slides from the dict's boards, projects and tasks; no section of its own
module: taskboard/report_deck.py
examples: (TC-7487) Acme's project dict → the deck bytes

read
req: LLR-5984.5
in: str board_path; bool every_kind = False
out: tuple(list[dict] records, int skipped)
func: R1's history reader, never raises: with `every_kind=True` every valid record in R1's every-kind shapes; a file it cannot read gives `([], 1)`
module: taskboard/history.py
examples: (TC-7473) R2's fixture board → its records

board_calendar
req: LLR-5984.5
in: Board board
out: Calendar cal
func: the board's working-day calendar: Monday to Friday and the holidays of `settings["calendar"]`
module: taskboard/models.py
examples: (TC-7473) R2's fixture board → the MX holidays

staged_calendar
req: LLR-5985.1
in: Board board
out: tuple(tuple[str, ...] codes, tuple[date, ...] add, tuple[date, ...] drop)
func: the lenient read of `settings["calendar"]`: the country codes, the added and dropped days
module: taskboard/models.py
examples: (TC-7475) R2's fixture board → codes `("MX",)` in `html.p-acme.sub`

compile_postmortem
req: LLR-5984.5
in: Board board; list[dict] records; str project_id; Calendar cal; date today
out: Postmortem? pm
func: R2's pure engine (integrated at `713f033`): a frozen `Postmortem` with `end_basis`, `summary`, sections (`StageRow.size_end` included) and skipped counts; None for an unknown project
module: taskboard/postmortem.py
examples: (TC-7481) `p-acme` → summary planned `51`, actual `68`, delta `17` (`closed_projects[0]`)

## Entities

[Interface: R3a exports]
desc: R3a's pure names in `postmortem_view.py` (landed before R3b): `axis_span`, `per_stage`, `num`, `sgn`, `owner_label`, `slip_name`, `baseline`, `stage_names`, `task_stage`, `COPY`, `SCOPE_WORDS`, `KIND_LABEL`, `ROW_CAP`

[Interface: workspace page]
desc: the page `report_workspace.render` writes: `SHELL` (sections `s-gantt`, `s-table`, `s-notes`, `s-milestones`), the script (`SECTIONS`, `defaultView`, `activeKinds`, `render()`, `reduce()` and `downloadView()` for «Download this view», the hash whitelists) and the data element; `reduce()` keeps a project only when a kept task uses it

[I/O: history.jsonl]
desc: each board's action log beside its file (R1); read by `history.read`

[I/O: reports folder]
desc: `<board dir>/reports/`, where `H` writes its HTML files

## Edges

[I/O: history.jsonl] ──▶ read
write_reports ──▶ render
write_reports ──▶ render_deck
render ──▶ embed_json
render ──▶ [Interface: workspace page]
write_reports ──▶ [I/O: reports folder]
