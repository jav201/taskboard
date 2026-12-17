# Code-Wire prototype — incG3 (views.py, app.py, keymap.py) — the stage gantt, the LOG band, the lower half and the stage move

Only the differences from `graph-baseline-G3.cw.md`, plus the new nodes the slice adds. TODAY
Thursday 2026-12-17; every computed value (headers, axes, folds, rows, LOG/rule rows, OPEN
ROADBLOCKS rows, AHEAD lines, THREAD lines, retro facts/blocks/log-back, legend cuts, stage
cells, stage moves) is read from `incG3/examples/examples.json`, produced by
`examples/compute_examples.py` under a throwaway HOME. The E1 rulings applied are R-E1-2
(`<`/`>` stage move in `keymap.py` + `app.py`), R-E1-3 (`Stage.closed`, `Roadblock.entry`,
`task_stage(project, task)`) and R-E1-4 (accepted G3 Q3–Q8; `TaskboardApp.stage_sel` is the one
selection).

## Nodes

render_gantt
req: HLR-5721, LLR-5721.1, LLR-5721.4, LLR-5728.1
in: Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None; int tick = 0; str? focus = None; str? previous = None; tuple? stage_sel = None; dict? stage_scope = None
out: Text frame
func: CHANGED: when the scope holds at least one staged project (`models.project_stages` non-empty) dispatch to `stage_gantt` with the stage selection and scope metadata; otherwise the shipped `_gantt_frame` path runs byte-identically
module: taskboard/views.py
examples: (TC-6381) `# acme` scope at 196×62 → stage head `◆ GANTT · STAGES`, right `▲2 blocked stages · 3 open roadblocks · 2 without follow-up`
examples: (TC-6381) Portal Acme focused at 196×62 → title `◆ GANTT · STAGES (focused: Portal Acme)`, right `▲1 blocked stage · 2 open roadblocks · 1 without follow-up`
examples: (TC-6384) board with no staged project at 196×62 → the shipped `◆ GANTT` frame, no `◆ GANTT · STAGES` head and no LOG band

render_view
req: HLR-5721, LLR-5721.4, LLR-5727.6
in: str mode; Board board; bool show_archived; str? selected_id; date? today = None; int width = 68; int height = 0; dict? line_map = None; str presentation = "grouped"; int tick = 0; str kanban_sort = "project"; str kanban_group = "project"; bool kanban_collapsed = False; str? kanban_focus = None; str? gantt_focus = None; str? gantt_previous = None; str lanes_presentation = "waves"; str focus_presentation = "cards"; str? search_query = None; TeamState? team_state = None; str team_filter = "equipo"; dict? setup_state = None; tuple? stage_sel = None; dict? stage_scope = None
out: Text frame
func: CHANGED: in the `gantt` branch pass the scope and selection to the stage path (on the filtered board with `bar_h = height - 2` and the two-row overlay shift when a query is active); when the scope holds no staged project the shipped call and bytes stay untouched
module: taskboard/views.py
examples: (TC-6406) Portal Acme at 196×62 with query `sso` → only `Login con SSO` task row drawn; LOG keeps `5` rows, OPEN ROADBLOCKS keeps `2` rows, two search-bar rows inserted
examples: (TC-6384) no staged project at 118×30 → the shipped frame byte-identical

stage_gantt
req: HLR-5721, HLR-5728, HLR-5729, LLR-5721.1, LLR-5727.6, LLR-5728.1, LLR-5728.2, LLR-5728.3, LLR-5728.4, LLR-5729.1
in: dict scope; tuple? sel; date today; int width; int height; str? search_query = None; dict? line_map = None
out: tuple(Text frame, list keys)
func: NEW: builds the stage frame — head `◆ GANTT · STAGES` with focus suffix and scope chip, right summary, two-row ruler, gantt rows at the chosen fold 0–4, LOG rule and rows, lower half (OPEN ROADBLOCKS + AHEAD, or RETRO), finished lines, THREAD at ≥45 rows, pinned legend, spare blank rows; every line exactly the width; keeps every row when height overflows (viewport scrolls); returns the `Text` and the drawn selection keys
module: taskboard/views.py
examples: (TC-6381) Portal Acme at 196×62 → title `◆ GANTT · STAGES (focused: Portal Acme)`, right `▲1 blocked stage · 2 open roadblocks · 1 without follow-up`
examples: (TC-6407) Portal Acme at 194×29 → fold `1`, `11` gantt rows in room `12`, spare `1`, total `26` rows against height `26`
examples: (TC-6409) `* every board` at 80×24 → fold `4`, `8` gantt rows, `24` rows before the legend, total `25` against height `21`, `scrolls` `True`
examples: (TC-6408) Portal Acme at 196×62 → legend equals `legend.196` (`legend_raw` at 196), at 118 `legend.118`, at 80 `legend.80`
examples: (TC-6404) Campaña Q4 focused at 196×62 → head right `finished · read back`, RETRO rule `── RETRO · Campaña Q4 finished Fri Nov 27 ──…`, facts `4`
examples: (TC-6406) Portal Acme with query `sso` at 196×62 → only `Login con SSO` task row; LOG `5` rows and OPEN ROADBLOCKS `2` rows kept

_stage_scope
req: HLR-5727, LLR-5727.1, LLR-5727.3
in: Board board; Board? lens_board = None; str? lens_tag = None; str? focused_project = None; bool show_archived = False; date today
out: tuple(list active, list finished, bool single, bool retro)
func: NEW: reads the scope — open board's unarchived staged projects with no lens/focus; batch-5 lens board's staged projects in its composition order with board/colour through `lens.origin`; the one focused staged project; splits active and finished (at least one unarchived task, all done, no open roadblock); archived projects are never in scope
module: taskboard/views.py
examples: (TC-6401) `# acme` → active `Portal Acme`, `Soporte Acme` (`dev/p-portal`, `ops/o-acme`), both needing the `▌` board mark
examples: (TC-6401) `* every board` → active `Portal Acme`, `App móvil`, `Soporte Acme`; finished `Campaña Q4` (`com/c-q4`)
examples: (TC-6401) focused Portal Acme → active `dev/p-portal` only, no `▌` mark
examples: (AT-5727) focused Campaña Q4 → `single` `True`, `retro` `True`

_stage_axis
req: HLR-5721, LLR-5721.2
in: list active; int field_w; date today
out: tuple(GanttAxis axis, dict marks)
func: NEW: fits the window to the active stages (start to plan end, or `Stage.closed` when later), the entries' dates, active goals and TODAY with a one-day margin either side, capped at 32 days before TODAY when several projects; chooses the smallest `GANTT_SCALES` scale holding the span; returns the goal `◆` cells in each project hue
module: taskboard/views.py
examples: (TC-6382) Portal Acme at 196 → start `2026-11-15`, end `2027-01-16`, k `0.5`, today cell `64`, goal cell `122`; at 118 k `1`, today `32`, goal `61`; at 80 k `2`, today `16`, goal `30`
examples: (TC-6382) `* every board` at 196 → start `2026-11-15`, end `2027-01-30`
examples: (TC-6382) Portal Acme ruler at 196 → the two plain lines equal `ruler_project_196` with `today Thu Dec 17`, `November 2026`, `December`, `January 2027` and the goal `◆`

_stage_gantt_rows
req: HLR-5721, HLR-5722, HLR-5728, HLR-5729, LLR-5721.3, LLR-5722.1, LLR-5728.1, LLR-5729.1, LLR-5729.3
in: list active; GanttAxis axis; int label_w; int chip_w; int width; int fold; tuple? sel; list keys; date today
out: list[str] rows
func: NEW: project span row (`▾` hue, bold fitted name, ` ▲<B>` over when blocked, ` ✓<D>` done when fold 4 folds done stages, shipped project span, due chip or `✓` done, `▌` mark when required), stage rows (`<glyph> <name>`, chip, ` <N>▸` folded, selection reverse), tasks in stage task order with shipped milestone/done/open reach cells and due chips; fold levels 0–4; no task in no stage and no project without stages; appends each drawn selection key `(project|stage|task, ...)` to `keys`
module: taskboard/views.py
examples: (TC-6383) Portal Acme at 196×62 fold `0` → `15` rows (1 project, `4` stages, `10` tasks), chips `Jan 15`, `Dec 23`, `Dec 21`, `Dec 22`, `Dec 23`, `Jan 15`, `Jan 6`, `Jan 8`, `Jan 15`; `counts.project` stages `4`, tasks `10`, entries `7`
examples: (TC-6383) `* every board` at 194×29 fold `4` → `8` rows; project rows `▾ Portal Acme ▲1 ✓2`, `▾ App móvil`, `▾ Soporte Acme ▲1 ✓1` with `▌` marks
examples: (TC-6411) Portal Acme at 80×24 fold `3` → `5` rows, stage folds `2▸`, `2▸`, `3▸`, `3▸`
examples: (TC-6407) Portal Acme with `s3` selected at 80×24 → fold `2` has `8` rows (`rows_by_fold_sel_s3_80`)
examples: (TC-6385) Portal Acme stage rows → `s1` `✓` done, `s2` `✓` done, `s3` `▲` blocked, `s4` `○` upcoming

_stage_cells
req: HLR-5722, LLR-5722.2, LLR-5722.3, LLR-5729.4
in: GanttAxis axis; Stage stage; str tone; date today; str? state = None
out: list[tuple(str, str)] cells
func: NEW: draws `┣` at start, `━` through plan end and `┫` at plan end in `over` while blocked, `reached` when done and the project hue otherwise; overrun `┅` in `soon` after plan end through `Stage.closed` cell plus closing `┫` in `soon` when closed after plan; clips `◂`/`▸` at a window edge; today column left blank over the bar; no bar when start or end is absent or unparsable
module: taskboard/views.py
examples: (TC-6386) Portal Acme `s3` blocked at 196×62 → bar cells `44` to `77` with `┣`/`┫` in `over` `#f43f5e`; today cell `64` blank
examples: (TC-6386) Portal Acme `s1` done → `reached` `#7a828c`; `s4` upcoming → `blue` `#60a5fa`
examples: (TC-6387) Campaña Q4 `q2` at 194×29 → plan bar ends at cell `67`, overrun cells `68` to `75` in `soon` `#fbbf24` with closing `┫` at `75`, `4` days late
examples: (TC-6414) stage with a missing start or `2026-13-40` end → no bar cells

_stage_state
req: HLR-5722, LLR-5722.1, LLR-5729.4
in: Board board; Project project; Stage stage; date today
out: str state
func: NEW: display state — `blocked` when `entries.stage_blocked(project, stage.id, today)`; else `done` when `stage.state == "done"`; else `upcoming` when start parses and is after today; else `late` when end parses and is before today; else `on track`; guards absent or unparsable dates
module: taskboard/views.py
examples: (TC-6385) Portal Acme → `s1` `done` (`#3f9c6d`), `s2` `done`, `s3` `blocked` (`#f43f5e`), `s4` `upcoming` (`#5b6675`)
examples: (TC-6385) App móvil `m1` → `on track` (`#f472b6`); Soporte Acme `o2` → `blocked`
examples: (TC-6414) stage with no dates → `on track`, no raise

_stage_chip
req: HLR-5722, LLR-5722.1, LLR-5729.4
in: Stage stage; str state; int chip_w
out: str chip
func: NEW: `✓` in `done` right-fitted when done; else `<md end>` in `over` for blocked or late and `mut` otherwise; blank when the end is absent or unparsable
module: taskboard/views.py
examples: (TC-6385) `s3` blocked at 196 → chip `Dec 23` in `over`; `s1` done → `✓` in `done`
examples: (TC-6414) stage end `2026-13-40` → blank chip

_log_rows
req: HLR-5723, LLR-5723.1, LLR-5723.4, LLR-5729.4
in: list active; GanttAxis axis; int label_w; int chip_w; int width; tuple? sel
out: list[str] rows
func: NEW: single-project scope draws one row per stage holding at least one entry of that stage (stage name in project hue or `reached` done, right chip entry count in `dim`); multi-project scope draws one row per active project (board mark `▌` when required, name in hue, chip all project entries); one lane row per open roadblock directly under its stage/project row in entry order; entries with no or unknown stage have no single-project row but still count in multi-project chips; lane selection reverse
module: taskboard/views.py
examples: (TC-6388) Portal Acme at 196×62 → `5` LOG rows: `Descubrimiento` `2`, `Diseño` `2`, `Integración` `3`, lane `e4` `2d`, lane `e6` `open`; `Lanzamiento` has no row; rule equals `logs.project.196x62.rule`
examples: (TC-6388) `* every board` at 194×29 → `6` rows: `▌ Portal Acme` (`7`), `▌ App móvil` (`3`), `▌ Soporte Acme` (`3`) and lanes under Portal Acme and Soporte Acme
examples: (TC-6391) entry dated `2026-10-01` before the window → no glyph on the LOG row, stage chip still counts it

_log_cells
req: HLR-5723, LLR-5723.2, LLR-5723.3, LLR-5723.4
in: GanttAxis axis; list entries
out: list[tuple(str, str)] cells
func: NEW: marks non-open entries on their dates — note `●` in `hd`, task `+` in `sky`, resolved roadblock life `△` in `mut` at opening, `─` in `reached` through resolution, `•` in `reached` at follow-ups, `✓` in `done` at resolution (notes/tasks win on the same date); open lane `▲` `over` at opening, `━` `over` through yesterday or the missed date while silent, `•` `over` follow-ups, `◇` `soon` on TODAY and `ink` after, silent `┄` `over` from missed date through yesterday with `◇` `over` at the missed date; clips at the field edge; out-of-window entries draw no mark and keep their count
module: taskboard/views.py
examples: (TC-6389) Portal Acme `Diseño` at 196×62 → `△───•───────✓─····●` at its dates (e3 opened Dec 2, follow-up Dec 4, resolved Dec 8, note e5 Dec 11)
examples: (TC-6390) Portal Acme `Integración` lane `e4` silent at 196 → `▲━•━━━━━━━•━◇┄┄┄` with chip `2d`; lane `e6` → `▲━•━` with next `◇` after TODAY and chip `open`
examples: (TC-6390) lane text cut at 118 and 80 → `El proveedor no entreg…` (`cuts.log_lane_fit_23`) and `El proveedor…` (`cuts.log_lane_fit_13`)
examples: (TC-6391) resolved roadblock straddling the window edge, open roadblock opened before the window → run clipped at cell `0`, no `△`/`▲`, chips keep counting
examples: (TC-6389) note and resolved roadblock on one date → `●` kept

_log_block_marks
req: HLR-5723, LLR-5723.3, LLR-5723.4
in: list[tuple(str, str)] cells; GanttAxis axis; Roadblock roadblock; date today
out: None
func: NEW: draws one open roadblock's lane marks in place — `▲` at opening, `━` through yesterday or the missed follow-up date while silent, `•` at follow-ups, `◇` at next date (`soon` on TODAY, `ink` after) or at the missed silent date in `over`, `┄` from missed date through yesterday; reads `Roadblock.entry` and the `parent` follow-up entries; clips to field edges and omits `▲` when the opening is before cell 0
module: taskboard/views.py
examples: (TC-6390) `e4` (`silent_days` `2`, next `2026-12-15`) at 196 → cells hold `▲━•━━━━━━━•━◇┄┄┄` with the silent `◇` in `over`
examples: (TC-6391) roadblock opened before the window → `━` from cell `0`, no `▲`

_log_point_marks
req: HLR-5723, LLR-5723.2
in: list[tuple(str, str)] cells; GanttAxis axis; Entry entry
out: None
func: NEW: draws one closed entry point — note `●` in `hd`, task `+` in `sky`, resolved roadblock opening `△` in `mut`; does not overwrite a note or task on the same date; out-of-window dates draw nothing
module: taskboard/views.py
examples: (TC-6389) note `e1` at `2026-11-16` → `●` in `hd`; task `e7` at `2026-12-16` → `+` in `sky`
examples: (TC-6389) a note and a resolved roadblock on one date → `●` remains

_roadblock_rows
req: HLR-5724, LLR-5724.1, LLR-5724.3, LLR-5724.4, LLR-5729.3
in: list active; int width; tuple? sel; date today
out: list[str] rows
func: NEW: OPEN ROADBLOCKS rule `── OPEN ROADBLOCKS <N> · <S> without follow-up|all followed up ──…── owner · open since · next follow-up · last note ──`, rows in roadblock order (silent first by descending `silent_days`, then followed by ascending days to next follow-up, ties entry order), `   none open` in `dim` when none, owner column `15` when any open roadblock has no owner, no rows for finished projects, every row padded to the width
module: taskboard/views.py
examples: (TC-6392) Portal Acme at 196×62 → rule holds `OPEN ROADBLOCKS 2 · 1 without follow-up`, order `e4`, `e6` (`roadblocks.project.196x62.order`), left `   none open` absent
examples: (TC-6392) `* every board` at 194×29 → `3` rows in order `o-e2`, `e4`, `e6` (`2` without follow-up)
examples: (TC-6394) list with an ownerless roadblock at 196 → owner column `15` cells, `2` open roadblocks counted

_roadblock_row
req: HLR-5724, LLR-5724.2, LLR-5724.3, LLR-5724.4, LLR-5729.3
in: Scoped scope; Roadblock roadblock; int width; int owner_w; bool selected; date today
out: str row
func: NEW: one responsive row — space, `▲`/`✓`, title fitted `40` (≥180) / `26` (100–179) / cells left (<100) in bright bold (reverse when selected), `<stage> · <project>` `28`/`20`/none, owner text `8` or `15` (`@<handle>` ink; `sin responsable` whole over bold), `since <wmd opened> · <age>d` `24`/`22`/`22`, follow-up `31`/`31`/`19` (silent ` NO FOLLOW-UP · <N>d ` reverse on `#f43f5e` plus ` was <md next>` over, dropped below 100), last note and stakeholders when more than `4` cells remain at ≥100; reads entry, stage and follow-ups from `Roadblock.entry` and `parent` entries
module: taskboard/views.py
examples: (TC-6393) Portal Acme `e4` at 196 → title `El proveedor no entrega la API de pagos`, `Integración · Portal Acme`, `@maria`, `since Wed Dec 9 · 8d`, `NO FOLLOW-UP · 2d  was Dec 15`, `last Dec 14: Sin respuesta; escalado a Jorge López …`
examples: (TC-6393) Portal Acme `e6` at 196 → `Ambiente de QA caído`, `@luis`, `since Tue Dec 15 · 2d`, `next Fri Dec 18`, `last Dec 16: Luis reinstala el servidor de QA`
examples: (TC-6394) ownerless `e4` at 196/118/80 → `sin responsable` whole, rows `ownerless.row_196`, `ownerless.row_118`, `ownerless.row_80`
examples: (TC-6395) `e4` at 118 → title `El proveedor no entrega l…`, `NO FOLLOW-UP · 2d  was Dec 15`; at 80 → `NO FOLLOW-UP · 2d` without ` was`, padded to `80` cells
examples: (TC-6417) title fit at 118 → `cuts.title_fit_26`; ownerless 80 row → `ownerless.row_80`

_ahead_line
req: HLR-5725, LLR-5725.1, LLR-5725.2
in: list active; int width; date today
out: str line
func: NEW: ` AHEAD ` title bold bright then event pieces `<two spaces><wmd date> <glyph> <words>` with date in `accent`: open roadblock next follow-up on/after TODAY `◇ follow-up «<text>» <owner text>`; non-done stage future start `┣ <name> starts`; non-done stage end (plan end or closed) on/after TODAY `┫ <name> ends` with ` · blocked` when blocked; active goal due on/after TODAY `◆ <goal title> · <project name>`; ordered by date, goal before non-goal on the same date; stops before the first piece that exceeds `width - 1`; pads to width without a cut mark; no past events and no finished-project events
module: taskboard/views.py
examples: (TC-6396) Portal Acme at 196×62 → ` AHEAD   Fri Dec 18 ◇ follow-up «Ambiente de QA caído» @luis  Wed Dec 23 ┫ Integración ends · blocked  Mon Dec 28 ┣ Lanzamiento starts  Fri Jan 15 ◆ Go-live · Portal Acme`
examples: (TC-6396) `* every board` at 196×62 → `ahead.all.196x62`; silent `e4` (next Dec 15, before TODAY) appears in no AHEAD line
examples: (TC-6397) Portal Acme at 118×30 → `ahead.project.118x30` (two events); at 80×24 → `ahead.project.80x24` (first event only); no piece starts beyond `width - 1`
examples: (TC-6397) a scope whose events are all in the past → ` AHEAD ` padded to the width

_thread_lines
req: HLR-5726, LLR-5726.1, LLR-5726.2, LLR-5726.3
in: list active; tuple? sel; int width; int height; date today
out: list[str] lines
func: NEW: draws after the AHEAD line one blank row and the THREAD only when height ≥ `45` (otherwise no rows): picks the selected roadblock when the selection is on an open or closed roadblock of the scope, else the first in roadblock order when any open, else the longest held days; header `── THREAD · «<text>» · <stage name> · <project name> ──…` with `THREAD` bold bright; fact lines `   <wmd date> <glyph> <words>` (`▲ opened · owner <owner display>`, `• <text>`, silent `◇ follow-up was due · nothing written since · <N> days` over, resolved `✓ <text>` done, next `◇ next follow-up` ink); stakeholder lines indented `15` cells `+ ` accent, name bright, role/email mut, unknown handles omitted; ownerless reads `sin responsable`
module: taskboard/views.py
examples: (TC-6398) Portal Acme at 196×62, no selection → header `── THREAD · «El proveedor no entrega la API de pagos» · Integración · Portal Acme ──…`; at 194×29 and 118×30 and 80×24 no THREAD row
examples: (TC-6399) Portal Acme `e4` thread → `   Wed Dec 9   ▲ opened · owner María Torres <maria.torres@estudio.mx>`, follow-ups, `   Tue Dec 15  ◇ follow-up was due · nothing written since · 2 days`; selecting `e6` → `   Fri Dec 18  ◇ next follow-up`
examples: (TC-6400) `e4` stakeholder line → `               + Jorge López · Proveedor · PagosYa · jlopez@pagosya.mx`; `* every board` selects `o-e2` → `               + Laura Méndez · Product owner · Acme · laura.mendez@acme.com`
examples: (TC-6400) ownerless roadblock → `opened · owner sin responsable`; unknown stakeholder handle → no line

_is_finished
req: HLR-5727, LLR-5727.3, LLR-5727.4
in: Board board; Project project; date today
out: bool finished
func: NEW: true when the project has at least one unarchived task, every unarchived task is done (`board.is_done`), and `entries.open_roadblocks(project, today)` is empty; finish date is the latest stage end (plan end, or `Stage.closed` when later)
module: taskboard/views.py
examples: (TC-6403) Campaña Q4 in `* every board` → finished `True`, finish date `2026-11-27` (`retro.finished`), `Nov 27` (`retro.finished_md`)
examples: (TC-6401) Portal Acme → finished `False`

_goal_of
req: HLR-5727, LLR-5721.2, LLR-5725.1, LLR-5727.4
in: Board board; Project project
out: Task? goal
func: NEW: the project's last non-archived milestone task in board task order, or None; its due date drives the ruler `◆` cell and the AHEAD goal event
module: taskboard/views.py
examples: (TC-6382) Portal Acme goal `Go-live` due `2027-01-15` → ruler cell `122` at 196 and 194, `61` at 118, `30` at 80
examples: (TC-6396) Portal Acme goal in AHEAD → `Fri Jan 15 ◆ Go-live · Portal Acme`

_retro_facts
req: HLR-5727, LLR-5727.4
in: Board board; Project project; date today
out: list[tuple(str, str)] facts
func: NEW: `<N> roadblocks · <H> days blocked in total` (held days of resolved roadblocks), `longest: «<text>» · <Nd> · @<owner>` when any roadblock, one line per stage closed after its plan `<name> ended <md closed>, <lat> days after its plan (<md plan end>)`, and each entry whose text starts (case-folded) `lección`/`leccion` in `accent`
module: taskboard/views.py
examples: (TC-6404) Campaña Q4 focused → `3 roadblocks · 13 days blocked in total`, `longest: «La imprenta se retrasa 5 días» · 7d · @carla`, `Producción ended Nov 10, 4 days after its plan (Nov 6)`, `Lección: pedir prueba de color a la imprenta antes de aprobar`

_retro_rows
req: HLR-5727, LLR-5727.5
in: Board board; Project project; int width; int height; date today
out: list[str] rows
func: NEW: RETRO rule `── RETRO · <project name> finished <wmd finish date> ──…`, facts, resolved roadblock rows (`✓` done, title fitted `40`/`26`/cells left, `<stage> · <project>`, owner text, `<md opened> → <md resolved> · held <Nd>`, `<N> follow-up|follow-ups`, `✓ <resolved text>`), and when height ≥ `45` a blank row, `── THE LOG, READ BACK ──…` and every entry in date order `<wmd date> <glyph> <text>  · <stage name>` plus `    • <text>` follow-ups and `    ✓ <text>` resolutions; no OPEN ROADBLOCKS list or AHEAD line; still drawn at 194×29 fold `1`
module: taskboard/views.py
examples: (TC-6404) Campaña Q4 at 196×62 → rule `── RETRO · Campaña Q4 finished Fri Nov 27 ──…`, facts `4`, at 194×29 fold `1` still drawn
examples: (TC-6405) Campaña Q4 at 194×29 → `3` block rows (`retro.blocks`); at 196×62 read-back `12` lines (`retro_log_back_count` `12`); at 194×29 and 118×30 no read-back rule or line

_stage_legend
req: HLR-5728, LLR-5728.2
in: int width
out: str legend
func: NEW: the pinned one-line stage legend fitted to the width in `dim`, `…` last cell when cut: `┣━┫ stage  ● on track  ▲ blocked  ✓ done  ○ upcoming   LOG: ● note  ▲ roadblock  • follow-up  ◇ follow-up date  ┄ no follow-up  ✓ resolved  + task   E entry`
module: taskboard/views.py
examples: (TC-6408) width `196` → the plain legend equals `legend.196` (`legend_raw`), width `118` → `legend.118`, width `80` → `legend.80`

_frame_rule
req: HLR-5728, LLR-5728.2, LLR-5728.3
in: str title; int width; str right = ""
out: str rule
func: NEW: section rule `── <title> <subtitle> ───…── <right> ──` filling the width with `─` in `frame`, title bold `bright`, subtitle/right `mut`/`dim`, measured by `vis` and padded exactly to the width
module: taskboard/views.py
examples: (TC-6408) LOG rule at 196 → `── LOG · the entries on the same days ──…` (`logs.project.196x62.rule`); OPEN ROADBLOCKS rule → `OPEN ROADBLOCKS 2 · 1 without follow-up`
examples: (TC-6408) RETRO rule at 196 → `── RETRO · Campaña Q4 finished Fri Nov 27 ──…` (`retro.rule`)

_literal_cell
req: HLR-5729, LLR-5729.3
in: str text; int width; str align = "left"
out: str cell
func: NEW: strips C0/C1 control bytes and DEL, reads tab/newline as one space, fits on the plain text (never after escaping), then escapes or builds explicit-style `Text` through shipped `views.to_text`; `[`, `]`, a trailing `\` and markup-like tags paint literally; a 400-character title is cut with `…` as the last cell and never wraps
module: taskboard/views.py
examples: (TC-6413) `El proveedor no entrega la API de pagos` at `26` cells → `El proveedor no entrega l…` (`cuts.title_fit_26`); at `40` cells → `El proveedor no entrega la API de pagos` (`cuts.title_fit_40`)
examples: (TC-6413) project/stage/entry name `[Ops] «[b]x[/b]» \` → painted literally in head, stage row, LOG label, OPEN ROADBLOCKS title and AHEAD line; `\x07` and `\x1b[31m` lose the control bytes
examples: (TC-6413) 400-character title → last cell `…`, no wrap

TaskboardApp.__init__
req: LLR-5729.1, LLR-5727.2
in: TaskboardApp self; str|Path? board_path = None; float team_sync_interval = 1800.0; Registry? registry = None
out: None
func: CHANGED: also sets `stage_sel = None` and the drawn-keys cache (`_stage_keys = []`); every shipped field and load stays
module: taskboard/app.py
examples: (AT-5729) a fresh app over the fixture → `stage_sel` `None`, `_stage_keys` `[]`; after drawing Portal Acme at 196×62 the cache holds `17` keys (`key_counts.project.196x62` `17`)

TaskboardApp.refresh_view
req: LLR-5721.4, LLR-5727.1, LLR-5728.4, LLR-5729.1
in: TaskboardApp self
out: None
func: CHANGED: in the gantt view, when the scope holds a staged project, builds the scope inputs with `_stage_scope`, paints `views.stage_gantt`, stores its drawn keys and keeps `stage_sel` on a drawn row via `_stage_sel_reset`; when no staged project is in scope the shipped `render_view` path stays untouched
module: taskboard/app.py
examples: (AT-5721) Desarrollo in the gantt at 196×62 → stage frame with `22` gantt rows (`rows.board.196x62`), `24` drawn keys (`key_counts.board.196x62`)
examples: (AT-5728) Portal Acme at 80×24 → fold `3`, `5` gantt rows, `7` drawn keys (`key_counts.project.80x24`)
examples: (AT-5722) Campaña Q4 focused at 194×29 → fold `1`, `4` gantt rows, `7` drawn keys (`key_counts.retro.194x29`)

TaskboardApp._stage_scope
req: LLR-5727.1, LLR-5727.2
in: TaskboardApp self
out: dict inputs
func: NEW: gathers the scope inputs (the open board or the lens board, the focus, the selected row and selected task) handed to `views`; board provenance through `lens.origin`; reads only and writes nothing
module: taskboard/app.py
examples: (AT-5727) `# acme` → lens scope inputs hold `2` projects (`Portal Acme`, `Soporte Acme`) and the chip `# acme · 2 boards · 2 projects`
examples: (AT-5727) `* every board` → lens scope inputs hold `3` boards and `4` projects, chip `every board · 3 boards · 4 projects`

TaskboardApp.action_cursor
req: LLR-5729.1
in: TaskboardApp self; int delta
out: None
func: CHANGED: in the stage gantt moves `stage_sel` one drawn key down/up (`↓`/`j`, `↑`/`k`) with clamp at the first and last row and repaints; other views keep the shipped `nav_model` cursor
module: taskboard/app.py
examples: (TC-6411) Portal Acme at 196×62, no selection → `↓` selects project, then Descubrimiento, then its first task, after the last task the first open roadblock row; `17` keys (`key_counts.project.196x62`); `↑` at the first row stays

TaskboardApp._select_first
req: LLR-5729.1, LLR-5721.4
in: TaskboardApp self
out: None
func: CHANGED: in the stage gantt keeps `stage_sel` on a drawn row; a folded-away selection heals to its nearest drawn ancestor (task to its stage to its project; a stage at fold 4 to its project); sets `selected_task_id` only when the selection is a task row and clears it on any other row; no drawn row clears `stage_sel`; shipped path untouched when no staged project
module: taskboard/app.py
examples: (TC-6411) Portal Acme at 80×24 fold `3` → a selected task `t-pagos` heals to Integración; selecting stage Descubrimiento keeps it and clears `selected_task_id`; `5` gantt rows (`rows.project.80x24`)
examples: (TC-6411) a scope change with no staged project → `stage_sel` cleared to `None`

TaskboardApp.action_focus_cycle
req: LLR-5727.2, LLR-5727.1
in: TaskboardApp self
out: None
func: CHANGED: in the stage gantt cycles `F` over the scope's staged projects in composition order and then off (`None`), lens scopes included; other views keep the shipped visible-project cycle; the head shows ` (focused: <project name>)`
module: taskboard/app.py
examples: (TC-6402) Desarrollo in the stage gantt with Portal Acme focused → `F` moves focus to App móvil, next `F` clears it; on `# acme` `F` cycles `Portal Acme` → `Soporte Acme` → none

TaskboardApp.action_focus_exit
req: LLR-5727.2, LLR-5729.1
in: TaskboardApp self
out: None
func: CHANGED: in the stage gantt `esc` clears search first, then focus, then leaves the lens as batch 5 defines; resets `stage_sel` and the keys when search or focus changes, merged with incT3's lens-leave order
module: taskboard/app.py
examples: (TC-6402) stage gantt with active search and focus → `esc` clears search, then focus, then leaves the lens (`3/3`); `stage_sel` resets at each change

TaskboardApp.enter_lens
req: LLR-5727.1, LLR-5727.2, LLR-5729.1
in: TaskboardApp self; str? tag
out: None
func: NEW (incT3, arrives with batch 5): the `enter_lens`/`leave_lens`/`set_scope`/`action_scope_pick` hooks compose the lens board from the batch-5 sources and reset the stage selection and keys on every scope change
module: taskboard/app.py
examples: (AT-5727) `#` then `↵` on `acme` → lens `# acme` with `2` boards, `2` projects and `stage_sel` cleared; `* every board` lens holds `3` boards, `4` projects

TaskboardApp._stage_sel_reset
req: LLR-5729.1
in: TaskboardApp self; list keys
out: tuple? sel
func: NEW: clears or clamps `stage_sel` when the scope changes or its row leaves the drawn keys; a staying task selection maps to its task key; no drawn row clears it to `None`
module: taskboard/app.py
examples: (TC-6411) a scope change with no staged project → `stage_sel` becomes `None`; a selection whose row leaves the drawn keys heals to the nearest drawn ancestor

TaskboardApp.action_stage_move
req: HLR-5729, LLR-5729.2, LLR-5729.5
in: TaskboardApp self; int delta
out: None
func: NEW: `<`/`>` (`delta` -1/+1): no selected task is a no-op; in a lens on another board's row refuses via `_foreign_refusal` with `<title> lives on <board name>. ↵ opens it there.`; orders the task's project stages by start (`models.project_stages(project)`, ties by order, missing start last); from no stage `>` moves to the first stage and `<` refuses; first-stage `<` and last-stage `>` refuse with exact messages; an accepted move takes one undo entry (`_snapshot`, restores the previous stage or no stage), saves with `board.save_atomic()` or `board.save()`, repaints, and reports `<task title> moved to <stage name>` through `_outcome(text, undo=True)`; refusals use `notify` (warning, markup off)
module: taskboard/app.py
examples: (TC-6420) Portal Acme stages order `s1` Descubrimiento, `s2` Diseño, `s3` Integración, `s4` Lanzamiento (`stage_move.order_names`); `t-pagos` in `s3` on `<` → `s2` Diseño with status `Pasarela de pagos moved to Diseño`; on `>` → `s4` Lanzamiento
examples: (TC-6420) task in no stage `t-carga` on `>` → `s1` Descubrimiento (`Pruebas de carga moved to Descubrimiento`); on `<` → `This task is in no stage: < has no previous stage.`
examples: (TC-6420) `t-entrev` in `s1` on `<` → `This task is already in the first stage.`; `t-golive` in `s4` on `>` → `This task is already in the last stage.`
examples: (TC-6420) `# acme` `t-mesa` on Soporte Acme's row → `Mesa de ayuda Acme lives on Operación. ↵ opens it there.` and no write; `u` after a move restores the previous stage (or no stage)

KEYMAP
req: LLR-5729.2, LLR-5729.5
in: none
out: tuple keys
func: CHANGED: adds exactly the two gantt-scoped rows `Key("less_than_sign", "<", "stage_move(-1)", "Stage−", views=("gantt",), group="task")` and `Key("greater_than_sign", ">", "stage_move(1)", "Stage+", views=("gantt",), group="task")` beside the `[`/`]` rows; `TaskboardApp.BINDINGS` gains their two generated bindings; every other row stays (batch 5's `#` tag_lens and incG2's `E` entry_strip arrive with their increments); the palette lists `< Stage−` and `> Stage+`
module: taskboard/keymap.py
examples: (TC-6412) stage gantt seat → the two new rows `<` `stage_move(-1)` and `>` `stage_move(1)` with views `gantt`; palette lists `# Tags`, `F Focus`, `E Entry`, `< Stage−`, `> Stage+`
examples: (TC-6419) `_character_to_key` for `<` → `less_than_sign`; for `>` → `greater_than_sign`

## Entities

[Data: TaskboardApp.stage_sel]
in: tuple?
desc: the one stage-gantt selection key — ("project", board id, project id), ("stage", board id, project id, stage id), ("task", board id, task id) or ("entry", board id, project id, entry id); the drawn row in reverse video; read by incG2's strip target; None when nothing is selected

[Data: TaskboardApp._stage_keys]
in: list[tuple]
desc: the drawn selectable keys of the last stage frame in draw order (projects, stages, tasks, open roadblocks), used by the cursor and the selection reset

[Interface: KEYMAP seat]
desc: the one key declaration list; incG3 adds only `<` and `>`
offers: (TC-6420) "< Stage−" → TaskboardApp.action_stage_move
offers: (TC-6420) "> Stage+" → TaskboardApp.action_stage_move

## Edges

render_gantt ──▶ stage_gantt
render_view ──▶ stage_gantt
stage_gantt ──▶ _stage_scope
stage_gantt ──▶ _stage_axis
stage_gantt ──▶ _stage_gantt_rows
stage_gantt ──▶ _log_rows
stage_gantt ──▶ _roadblock_rows
stage_gantt ──▶ _ahead_line
stage_gantt ──▶ _thread_lines
stage_gantt ──▶ _retro_rows
stage_gantt ──▶ _stage_legend
stage_gantt ──▶ _frame_rule
_stage_axis ──▶ _goal_of
_stage_gantt_rows ──▶ _stage_state
_stage_gantt_rows ──▶ _stage_chip
_stage_gantt_rows ──▶ _stage_cells
_stage_gantt_rows ──▶ _literal_cell
_log_rows ──▶ _log_cells
_log_rows ──▶ _log_block_marks
_log_rows ──▶ _log_point_marks
_roadblock_rows ──▶ _roadblock_row
_roadblock_row ──▶ _literal_cell
_retro_rows ──▶ _retro_facts
_retro_rows ──▶ _is_finished
TaskboardApp.refresh_view ──▶ TaskboardApp._stage_scope
TaskboardApp.refresh_view ──▶ stage_gantt
TaskboardApp.refresh_view ──▶ [Data: TaskboardApp._stage_keys]
TaskboardApp.refresh_view ──▶ [Data: TaskboardApp.stage_sel]
TaskboardApp._stage_scope ──▶ [Data: TaskboardApp.stage_sel]
TaskboardApp.action_cursor ──▶ [Data: TaskboardApp._stage_keys]
[Data: TaskboardApp._stage_keys] ──▶ TaskboardApp.action_cursor
[Data: TaskboardApp.stage_sel] ──▶ TaskboardApp.action_cursor
TaskboardApp._select_first ──▶ [Data: TaskboardApp.stage_sel]
TaskboardApp._select_first ──▶ TaskboardApp._stage_sel_reset
TaskboardApp.action_focus_cycle ──▶ TaskboardApp.refresh_view
TaskboardApp.action_focus_exit ──▶ TaskboardApp._stage_sel_reset
TaskboardApp.enter_lens ──▶ TaskboardApp._stage_sel_reset
TaskboardApp._stage_sel_reset ──▶ [Data: TaskboardApp.stage_sel]
TaskboardApp.action_stage_move ──▶ [Data: TaskboardApp.stage_sel]
TaskboardApp.action_stage_move ──▶ TaskboardApp.selected_task
TaskboardApp.action_stage_move ──▶ TaskboardApp._snapshot
TaskboardApp.action_stage_move ──▶ TaskboardApp._outcome
TaskboardApp.action_stage_move ──▶ TaskboardApp.refresh_view
[Interface: KEYMAP seat] ──▶ TaskboardApp.action_stage_move
[Outside: key less_than_sign] ──▶ TaskboardApp.action_stage_move
when: TaskboardApp.view_mode is "gantt" and TaskboardApp.stage_sel is a task row
[Outside: key greater_than_sign] ──▶ TaskboardApp.action_stage_move
when: TaskboardApp.view_mode is "gantt" and TaskboardApp.stage_sel is a task row

> ## Requirement coverage
> HLR-5721 → render_gantt, render_view, stage_gantt, _stage_axis, _stage_gantt_rows
> HLR-5722 → _stage_cells, _stage_state, _stage_chip, _stage_gantt_rows
> HLR-5723 → _log_rows, _log_cells, _log_block_marks, _log_point_marks
> HLR-5724 → _roadblock_rows, _roadblock_row
> HLR-5725 → _ahead_line
> HLR-5726 → _thread_lines
> HLR-5727 → _stage_scope, TaskboardApp._stage_scope, render_view, _is_finished, _goal_of, _retro_facts, _retro_rows, TaskboardApp.action_focus_cycle, TaskboardApp.action_focus_exit, TaskboardApp.enter_lens
> HLR-5728 → render_gantt, stage_gantt, _stage_gantt_rows, _stage_legend, _frame_rule
> HLR-5729 → stage_gantt, _stage_gantt_rows, _literal_cell, TaskboardApp.action_cursor, TaskboardApp._select_first, TaskboardApp._stage_sel_reset, TaskboardApp.action_stage_move, KEYMAP
> LLR-5721.1 → render_gantt, stage_gantt
> LLR-5721.2 → _stage_axis, _goal_of
> LLR-5721.3 → _stage_gantt_rows
> LLR-5721.4 → render_gantt, render_view, TaskboardApp.refresh_view, TaskboardApp._select_first
> LLR-5722.1 → _stage_state, _stage_chip, _stage_gantt_rows
> LLR-5722.2 → _stage_cells
> LLR-5722.3 → _stage_cells
> LLR-5723.1 → _log_rows
> LLR-5723.2 → _log_cells, _log_point_marks
> LLR-5723.3 → _log_cells, _log_block_marks
> LLR-5723.4 → _log_rows, _log_cells, _log_block_marks
> LLR-5724.1 → _roadblock_rows
> LLR-5724.2 → _roadblock_row
> LLR-5724.3 → _roadblock_rows, _roadblock_row
> LLR-5724.4 → _roadblock_rows, _roadblock_row
> LLR-5725.1 → _ahead_line
> LLR-5725.2 → _ahead_line
> LLR-5726.1 → _thread_lines
> LLR-5726.2 → _thread_lines
> LLR-5726.3 → _thread_lines
> LLR-5727.1 → _stage_scope, TaskboardApp._stage_scope, TaskboardApp.refresh_view, TaskboardApp.action_focus_cycle, TaskboardApp.enter_lens
> LLR-5727.2 → TaskboardApp.__init__, TaskboardApp.action_focus_cycle, TaskboardApp.action_focus_exit, TaskboardApp._stage_scope, TaskboardApp.enter_lens
> LLR-5727.3 → _stage_scope, _is_finished
> LLR-5727.4 → _is_finished, _retro_facts, _retro_rows, _goal_of
> LLR-5727.5 → _retro_rows
> LLR-5727.6 → render_view, stage_gantt
> LLR-5728.1 → render_gantt, stage_gantt, _stage_gantt_rows
> LLR-5728.2 → stage_gantt, _stage_legend, _frame_rule
> LLR-5728.3 → stage_gantt, _frame_rule
> LLR-5728.4 → stage_gantt, TaskboardApp.refresh_view
> LLR-5729.1 → stage_gantt, _stage_gantt_rows, TaskboardApp.__init__, TaskboardApp.refresh_view, TaskboardApp.action_cursor, TaskboardApp._select_first, TaskboardApp.action_focus_exit, TaskboardApp.enter_lens, TaskboardApp._stage_sel_reset
> LLR-5729.2 → KEYMAP, TaskboardApp.action_stage_move
> LLR-5729.3 → _literal_cell, _stage_gantt_rows, _roadblock_row, _roadblock_rows
> LLR-5729.4 → _stage_cells, _stage_state, _stage_chip, _log_rows
> LLR-5729.5 → TaskboardApp.action_stage_move, KEYMAP
