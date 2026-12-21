# Code-Wire prototype — incR3 (postmortem_view.py, app.py, keymap.py, modals.py | report_html.py, report_workspace.py) — the postmortem view and the H section

Only the differences from `graph-baseline-R3.cw.md`, plus the new nodes the slice adds. TODAY
Friday 2026-12-18. Every value is read from `incR3/examples/examples.json` (the run uses R2's
mirror on R2's fixture, `provenance.engine`; a value in parentheses is that run's, the key wins).
R2's engine is consumed only through the entity `[Outside: R2 postmortem.py]` (interfaces.md
§R2→R3, the field names of I-R3-1). Two file groups (split proposed, R-E1-R3-1): **R3a**, the
nodes of `postmortem_view.py`, `app.py`, `keymap.py` (the seat entity) and `modals.py`; **R3b**,
the nodes of `report_html.py` and the entity `[Interface: workspace page]` (`report_workspace.py`).

Every painter in `postmortem_view.py` returns a Rich `Text` built from pieces (`Text()`,
`append`, `Text.assemble`) — never a markup parser over a stored string — so the markup census
trusts each `-> Text` call with no new exemption (LLR-5981.4). The field's ground and the ruler are
the shipped `views.gantt_field_text` / `gantt_ruler_texts`, whose cells hold app glyphs only. The
examples below quote plain text; the tones are `tones`.

## Nodes

cols_for
req: LLR-5973.2, LLR-5973.6
in: int bw; Postmortem pm
out: tuple(Cols cols, GanttAxis ax)
func: NEW: the tier by the body width (≥150: 26, 12, 7, right ≥40; ≥100: 24, 11, 7, 0; else 15, 7, 0, 0), gutters 4 with an end column else 3; the field = min(avail, need / k + 2) with avail = max(10, bw − columns − gutters − right_min) and k the smallest `GANTT_SCALES` holding the span; right = the rest, 0 under 12; the axis `views.gantt_axis(field, today, lo, hi, lo)`
module: taskboard/postmortem_view.py
examples: (TC-7420) Acme, bw `195` → label `26`, chip `12`, field `101`, end `7`, right `45` (`frames.p-acme.196x62.cols`)
examples: (TC-7420) Acme, bw `79` → `15`, `7`, `51`, `0`, `0` (`frames.p-acme.80x24.cols`)
examples: (TC-7424) Acme, bw `39` → field `10` at least (`frames.p-acme.40x12.cols`)

axis_span
req: LLR-5973.3
in: Postmortem pm
out: tuple(date lo, date hi)
func: NEW: the earliest and latest of the end day, the start day, the summary's planned start and end, each stage's planned start, planned end, start and closed day, and the values of the stage-end and project-due slips; less one day, plus two
module: taskboard/postmortem_view.py
examples: (TC-7421) Acme → `2026-09-06`, `2026-12-13`; Initech → `2026-11-01`, `2026-12-25` (its Diseño stage end moved to Dec 23)

head_text
req: LLR-5974.1, LLR-5974.2, LLR-5974.3, LLR-5974.4
in: Postmortem pm; Text chip; int width; date today
out: Text head
func: NEW: the board chip, `◆ POSTMORTEM · <name cut 40>`, the status piece (`· <status> <Ddd Mon D>` closed, `· OPEN — numbers to <Ddd Mon D>` open), ` · <n> tasks · <m> stages`; at the right the plan against actual from the summary (long, short); drops the pieces in the order of LLR-5974.3 until it fits with 3 cells to spare; `—` for an unknown count
module: taskboard/postmortem_view.py
examples: (TC-7426) Acme at `196` → `frames.p-acme.196x62.head` («… completed Fri Dec 11 · 12 tasks · 5 stages … plan 51 wd → actual 68 wd · +17 wd (+33%)»)
examples: (TC-7427) Initech at `196` → «OPEN — numbers to Fri Dec 18» … «plan 29 wd to Dec 11 · 34 wd so far»
examples: (TC-7428) Acme at `80` → `frames.p-acme.80x24.head` («… completed Fri Dec 11      51→68wd +17»)
examples: (TC-7429) Acme with no planned days → `variants.head_unknown_plan_196x62` («plan — wd → actual 68 wd»)

legend_text
req: LLR-5974.5, LLR-5974.6
in: Postmortem pm; int width
out: Text legend
func: NEW: ` PLAN VS ACTUAL · plan = ` and the plan's source from the stage rows' `planned_from` (kept / stored, bold soon / mixed), then the full, short or no bar key by fit
module: taskboard/postmortem_view.py
examples: (TC-7430) Acme → «the plan as kept»; App móvil → «the stages' dates as they are now (no plan was kept)»; one stage stored → `variants.legend_mixed_196x62`
examples: (TC-7431) Acme at `80` → «… ╌ plan  ━ actual  ┅ past»; at `60` → no key

ruler_texts
req: LLR-5973.4
in: GanttAxis ax; Postmortem pm; Cols cols; int width; date today
out: list[Text] rows
func: NEW: the shipped month and day rows on the axis with `▽` (mut) at the planned end's end cell and `▼` (bright) at a closed project's end day; `today <Ddd Mon D>` right-aligned in label + gutter + chip less one, in the accent
module: taskboard/postmortem_view.py
examples: (TC-7422) Acme at 196×62 → `frames.p-acme.196x62.ruler`; Initech → no `▼`

row
req: LLR-5973.1
in: Cols cols; Text label; Text chip; Text field; Text end; Text right; int bw
out: Text line
func: NEW: label, space, chip, space, field, space, (end, space), (right cut with `…`), the whole padded or cut to `bw`
module: taskboard/postmortem_view.py
examples: (TC-7419) every body row of `frames.p-acme.<size>.body` is `bw` cells

rule_row
req: LLR-5976.1, LLR-5977.1, LLR-5978.1, LLR-5979.1, LLR-5980.1
in: str title; str tail; str key; int bw
out: Text rule
func: NEW: `── <TITLE><tail> ` (`frame`, bold bright, mut) + `─` to the width + ` <key> ` at the right when bw ≥ 150; cut to bw − 1 with `…` and a space when the title and tail do not fit
module: taskboard/postmortem_view.py
examples: (TC-7436) ROADBLOCKS of Acme at bw `195` → `frames.p-acme.196x62.body[7]`

project_cells
req: LLR-5975.1
in: GanttAxis ax; Postmortem pm; str hue
out: list[tuple[str, str]] cells
func: NEW: the planned span `╌` (mut); the actual start → end `─` in the hue up to the planned end's cell, `┄` (soon) past it; `●` on the start; `┤` on a closed project's end (soon when past the plan), `▶` on an open project's
module: taskboard/postmortem_view.py
examples: (TC-7432) Acme → `frames.p-acme.196x62.body[0]`'s field; Initech → its `▶` on Dec 18

stage_chip
req: LLR-5975.2
in: StageRow stage; int width; int? so_far = None
out: Text chip
func: NEW: `<planned>→<actual>wd` and ` +d` / ` -d` / ` =` (the actual = R2's actual days, or its days so far for an active stage); only the sign part under 10 cells; `<planned>wd` with no actual
module: taskboard/postmortem_view.py
examples: (TC-7433) `formats.chips` («  10→13wd +3», «     5→5wd =», «    9→7wd -2», «     +3», «         5wd»); Initech's Diseño, so far `24` → «19→24wd +5»

stage_cells
req: LLR-5975.3
in: GanttAxis ax; StageRow stage; date end; str hue; Calendar cal
out: list[tuple[str, str]] cells
func: NEW: the planned span `╌` with `╶` `╴` ends (mut); `┣` on the start, `━` in the hue through the working day the planned size ends (`dates.add_workdays`), `┅` (soon) past it, `┫` on the closed day (soon past the size) or `▶` bold hue at `end` for an active stage
module: taskboard/postmortem_view.py
examples: (TC-7434) `formats.stage_past` (size ends `2026-10-09`) → `formats.stage_past.cells`; `formats.stage_active.cells`

stage_right
req: LLR-5975.4
in: StageRow stage; int rbs; int slips; int added
out: Text right
func: NEW: `still open` (active) or R2's `why` (no actual), `started <n> wd late` (start_shift > 0), `▲ <n>`, `<n> slip(s)`, `+<n> added`, joined by ` · `
module: taskboard/postmortem_view.py
examples: (TC-7435) start shift `8`, 1, 1, 1 → `formats.start_shift_right` («started 8 wd late · ▲ 1 · 1 slip · +1 added»)

stage_rows
req: LLR-5975.1, LLR-5975.4, LLR-5981.1
in: Postmortem pm; Board board; Cols cols; GanttAxis ax; int bw
out: list[Text] rows
func: NEW: R2's stage notes as note rows, the project row, one row per stage in R2's order with its end chip (`<Mon D>` / `so far` / `—`); counts per stage: roadblocks by `stage_id`, slips by a stage end's `ref_id` or a task due's task stage on the board, added tasks by their task's stage on the board
module: taskboard/postmortem_view.py
examples: (TC-7435) Acme at 196×62 → `frames.p-acme.196x62.body[0..5]`

roadblock_cells
req: LLR-5976.3
in: GanttAxis ax; RoadblockRow rb; date end
out: list[tuple[str, str]] cells
func: NEW: `─` (over) opened → resolved or end; `┄` (bold over) over each silent span; `•` (ink) on each follow-up day; `▲` (bold over) on the opened day; on the last cell `✓` (bold done) resolved, `▶` (bold over) not
module: taskboard/postmortem_view.py
examples: (TC-7438) `formats.roadblock` → cells `formats.roadblock.cells`; opened `18`, follow-ups `19`, `24`, silent `26`–`29`, resolved `30`

roadblock_rows
req: LLR-5976.1, LLR-5976.2, LLR-5976.5, LLR-5981.2
in: Postmortem pm; dict stage_names; Cols cols; GanttAxis ax; int bw
out: list[Text] rows
func: NEW: the ROADBLOCKS rule (count, days open, days without follow-up, still open, key), R2's notes, one row per roadblock (at most 50, then the "more" line): ` ▲ <text>`, `<days open>wd`, the cells, the end chip, `@<handle>` / `no owner` · stage · `<n> wd silent`; `   no roadblock was logged` with none
module: taskboard/postmortem_view.py
examples: (TC-7437) Acme at 196×62 → `frames.p-acme.196x62.body[7..11]`
examples: (TC-7452) the hostile project → `52` rows, the last `copy_examples.more_roadblocks_950`

owner_bar
req: LLR-5976.4
in: int days_open; int days_silent; int per; int width
out: Text bar
func: NEW: `━` for the open days less the silent ones and `┄` for the silent ones at `per` cells a day, never past `width`, on an empty ground
module: taskboard/postmortem_view.py
examples: (TC-7439) `formats.owner_bars` (14, 3, 2, 40 → 22 `━` and 6 `┄`; 90, 0, 1, 40 → 40 `━`)

owner_rows
req: LLR-5976.4, LLR-5976.5, LLR-5981.2
in: Postmortem pm; Cols cols; GanttAxis ax; int bw
out: list[Text] rows
func: NEW: the BY OWNER rule; one row per owner in R2's order (at most 50): the label, `<n> block(s)` (the count alone under 10 cells), the bar at max(1, min(2, field // top)) cells a day, `<d> wd open · <s> wd without follow-up · <n> open`
module: taskboard/postmortem_view.py
examples: (TC-7439) Acme at 196×62 → `frames.p-acme.196x62.body[13..16]`; the hostile project → `52` rows

kind_cells
req: LLR-5977.2
in: GanttAxis ax; list weeks; int index; int top; str tone
out: list[tuple[str, str]] cells
func: NEW: for each listed week with a count, its Monday to Friday cells at `EIGHTHS[max(1, round(8 × count / top))]` in the kind's tone
module: taskboard/postmortem_view.py
examples: (TC-7442) `variants.entries_two_heights` → the 2-entry week `█`, the 1-entry weeks `▄`

entry_rows
req: LLR-5977.1, LLR-5977.2
in: Postmortem pm; Cols cols; GanttAxis ax; int bw
out: list[Text] rows
func: NEW: the ENTRIES BY KIND rule (total, `1 week` / `<n> weeks`, tallest); R2's notes; one row per kind in R2's order with its total chip, cells and `<total> <label> · busiest week <Mon D>`
module: taskboard/postmortem_view.py
examples: (TC-7441) Acme → «15 in 14 weeks»; Initech → «1 in 1 week»

added_rows
req: LLR-5978.1, LLR-5978.2, LLR-5978.3, LLR-5981.2
in: Postmortem pm; Board board; Cols cols; GanttAxis ax; int bw
out: list[Text] rows
func: NEW: the ADDED AFTER THE START rule (n of total, share, `after <Ddd Mon D>`), R2's notes, one row per added task (at most 50): ` + <title>` (`(deleted task)`), `+` bold bright on its added day, `<Mon D>`, `<stage> · moved in`; `   no task was added after the start` with none
module: taskboard/postmortem_view.py
examples: (TC-7443) Acme → «── ADDED AFTER THE START · 4 of 12 tasks (33%) · after Mon Sep 7 ──…»

slip_cells
req: LLR-5979.2
in: GanttAxis ax; tuple values
out: list[tuple[str, str]] cells
func: NEW: `◇` (mut) on the first value, `╌` (soon) to the last, `◆` (soon) on each value between, `◆` bold soon on the last
module: taskboard/postmortem_view.py
examples: (TC-7447) `formats.slip.values` → `formats.slip.cells` (cells `66`, `73`, `79`, `80`)

slip_rows
req: LLR-5979.1, LLR-5979.2, LLR-5981.2
in: Postmortem pm; Cols cols; GanttAxis ax; int bw
out: list[Text] rows
func: NEW: the DATE SLIPS rule (`<slips> dates moved later, <rows> items`, the project's due `<n>× (+<d> wd)`, or `no data`), R2's notes, one row per slip (at most 50): the name (bold bright for the project's due), `+<days>wd`, the cells, `<Mon D>` of the last value, `<scope words> · <n>× · <values joined by →>` cut with `…`
module: taskboard/postmortem_view.py
examples: (TC-7446) Acme → «── DATE SLIPS · 14 dates moved later, 11 items · the project's due 2× (+8 wd) ──…»; App móvil → «· no data» and «   ◌ no data before 2026-09-01»

phase_bar
req: LLR-5980.2
in: int? median; int? p90; int top; int width
out: Text bar
func: NEW: scale = max(1, min(4, (width − 2) // top)); `━` × median (hd), `╌` up to p90 (mut), `┤`, or `▸` when p90 passes the field
module: taskboard/postmortem_view.py
examples: (TC-7449) `formats.phase_bars` (2, 3, 10, 100 → «━━━━━━━━╌╌╌╌┤»; 20, 61, 10, 40 → 39 `━` and `▸`)

phase_rows
req: LLR-5980.1, LLR-5980.2, LLR-5980.3
in: Postmortem pm; list phases; Cols cols; GanttAxis ax; int bw
out: list[Text] rows
func: NEW: the PHASE LEAD TIMES rule and key; R2's notes; one row per R2 phase row (chip `<median>wd` or `—`, the bar, `<n> tasks · p90 <p> · max <m> · <n> still in it`, the first phase's note); the lead row `lead time  <phases[1]> → <phases[-1]>` when R2's lead count > 0
module: taskboard/postmortem_view.py
examples: (TC-7450) Acme → «lead time  Doing → Done» chip «8wd»; lead count `0` → `variants.lead_count_0_rows`

note_rows
req: LLR-5981.1
in: tuple notes; int bw
out: list[Text] rows
func: NEW: each R2 note as `   ◌ <note plain line>` in soon
module: taskboard/postmortem_view.py
examples: (TC-7451) Acme's unforeseen note → «   ◌ 1 task has no known added day»

foot_row
req: LLR-5981.3
in: tuple codes; int skipped; int bw
out: Text foot
func: NEW: `copy.foot` with the calendar codes joined by `, ` and ` · <n> history lines skipped` when the reader's plus R2's skipped count is not 0
module: taskboard/postmortem_view.py
examples: (TC-7453) codes `("MX",)`, skipped `5` → `skipped_foot`

body_rows
req: LLR-5973.1, LLR-5982.2
in: Postmortem pm; Board board; Cols cols; GanttAxis ax; int bw; int skipped
out: tuple(list[Text] rows, dict[str, int] anchors)
func: NEW: the seven sections in `constants.sections` order, a blank row before each but the first, then a blank row and the foot; `anchors` = each section's first row
module: taskboard/postmortem_view.py
examples: (TC-7457) Acme at 196×62 → `53` rows, anchors `frames.p-acme.196x62.anchors` (stages `0`, roadblocks `7`, owners `13`, entries `18`, added `25`, slips `32`, phases `45`)

PostmortemView.__init__
req: LLR-5970.1, LLR-5971.1
in: str project_id; str board_path
out: None
func: NEW: holds the project id and the open board's path; no read yet
module: taskboard/postmortem_view.py
examples: (TC-7400) `p-acme` → a postmortem for Portal Acme

PostmortemView.compose
req: LLR-5973.1, LLR-5973.5
in: (none)
out: ComposeResult widgets
func: NEW: `Static#pm-head`, `#pm-legend`, `#pm-ruler` (2 rows), `VerticalScroll#pm-scroll` (`overflow-y: scroll`, the scrollbar always 1 column, not focusable) holding `Static#pm-body`, then a bottom `Vertical` of `Ribbon(id="ribbon")`, P0's `StatusRow` and `Static#pm-keys`; every Static `markup=False`
module: taskboard/postmortem_view.py
examples: (TC-7419) at 196×62 → rows 1–4 pinned, `55` body rows, the last three rows ribbon / status / keys

PostmortemView._compile
req: LLR-5970.6, LLR-5983.3
in: date today
out: Postmortem pm
func: NEW: one `history.read(board_path, every_kind=True)` and one `compile_postmortem(board, records, project_id, models.board_calendar(board), today)`; keeps the reader's skipped count
module: taskboard/postmortem_view.py
modify: [Data: PostmortemView.pm] (replace)
examples: (TC-7405) an unreadable history → records `[]` passed (never `None`), skipped `1`

PostmortemView.on_mount
req: LLR-5970.6, LLR-5973.5
in: (none)
out: None
func: NEW: sets the ribbon's clocks from the board (the shared `_tick` updates it; no interval here); `_paint` — the compilation was made by `open_postmortem` before the push (LLR-5970.7), so the mount reads nothing
module: taskboard/postmortem_view.py
examples: (TC-7405) one read and one compile per opening, both before the push

PostmortemView._paint
req: LLR-5973.1, LLR-5983.2
in: (none)
out: None
func: NEW: from the held compilation and the size: `cols_for`, `head_text`, `legend_text`, `ruler_texts`, `body_rows` (keeps the anchors), `key_line(constants.key_pairs, W − 2)`; reads no file, compiles nothing
module: taskboard/postmortem_view.py
modify: [Data: PostmortemView.anchors] (replace)
examples: (TC-7465) a resize 196×62 → 80×24 → read and compile spies unchanged

PostmortemView.on_resize
req: LLR-5983.2
in: Resize event
out: None
func: NEW: `_paint`
module: taskboard/postmortem_view.py
examples: (TC-7465) within `perf.paint_seconds` on the big board

PostmortemView.on_date_change
req: LLR-5983.3
in: date today
out: None
func: NEW: `_compile(today)` and `_paint`
module: taskboard/postmortem_view.py
examples: (TC-7466) Initech, Sat Dec 19 → «OPEN — numbers to Sat Dec 19»

PostmortemView.action_close
req: LLR-5982.1
in: (none)
out: None
func: NEW: `esc`: pops the postmortem
module: taskboard/postmortem_view.py
examples: (TC-7456) over `P`'s list → the list on top, its highlight kept

PostmortemView.action_section
req: LLR-5982.2
in: int step
out: None
func: NEW: `tab` (+1) / `⇧tab` (−1): the next or previous of the seven sections, wrapping; scrolls the body to its anchor (Textual clamps at the end)
module: taskboard/postmortem_view.py
examples: (TC-7457) Acme at 194×29, `tab` ×4 → offset `25` (`anchors.added`); `tab` ×5 → offset `31` (`max_scroll`, clamped); Initech `⇧tab` → offset `7`

PostmortemView.action_scroll
req: LLR-5982.3
in: int step
out: None
func: NEW: `↓`/`j` (+1), `↑`/`k` (−1): the body one row
module: taskboard/postmortem_view.py
examples: (TC-7458) `j` → offset `1`

PostmortemView.action_page
req: LLR-5982.3
in: int step
out: None
func: NEW: `pgdn` / `pgup`: the body by its rows less 2, at least 1
module: taskboard/postmortem_view.py
examples: (TC-7458) Acme at 194×29, `pgdn` → offset `20`

PostmortemView.action_report
req: LLR-5982.5
in: (none)
out: None
func: NEW: `H`: `app.postmortem_report(project_id)`
module: taskboard/postmortem_view.py
examples: (TC-7460) Acme → one workspace file with `<section id="s-postmortem">`

PostmortemView.action_open_export
req: LLR-5982.6
in: (none)
out: None
func: NEW: `o`: the presentation's rule — opens the app's live offer once and clears it
module: taskboard/postmortem_view.py
modify: [Data: TaskboardApp._report_offer] (clear)
examples: (TC-7461) an offer 3 s old → `_open_report(<path>)` once

TaskboardApp.action_postmortem
req: LLR-5970.1, LLR-5970.2, LLR-5970.3, LLR-5970.4, LLR-5970.5, LLR-5970.7, LLR-5970.8, LLR-5972.3
in: (none)
out: None
func: NEW: `r`: the lens refusal (`_board_wide_refusal("Postmortem")`); the kanban or the gantt only (`copy.refuse_view`); the planned project (focused, else the selected card's; `copy.refuse_no_project`); a project with no stage refused (`copy.refuse_no_stages`); else `open_postmortem(project.id)`; every notice titled `Postmortem`, severity warning, markup off
module: taskboard/app.py
examples: (TC-7400) kanban, `F` on Acme → the postmortem for `p-acme`
examples: (TC-7401) the agenda → «Opens from the kanban or the gantt: focus a project with F, then r.»
examples: (TC-7403) a stageless «Portal Globex» → `copy_examples.refuse_no_stages_globex`

TaskboardApp.open_postmortem
req: LLR-5970.1, LLR-5970.7, LLR-5971.1, LLR-5971.2
in: str project_id
out: None
func: NEW: refuses a project with no stage (`copy.refuse_no_stages`); builds the postmortem and compiles it before the push; a raising compilation → `copy.refuse_failed` with the class name, R2's `None` → with `copy.no_compilation`, and nothing pushed; else pushes it over the current screen
module: taskboard/app.py
examples: (TC-7406) the engine raising `ValueError` → `copy_examples.refuse_failed_value`, the stack unchanged

TaskboardApp.postmortem_report
req: LLR-5982.5, LLR-5982.7
in: str project_id
out: Path? first
func: NEW: the open board's lane by `PresentScreen._deck_lane`'s rule (registry id, name, colour, or the label); `report_html.extract([lane], people, marks, today, project="<board key>:<project id>")`; `_write_report(lambda: write_reports(d, ("workspace",), <board dir>/reports, today), folder)`; sets the `o` offer for 10 s when a path comes back
module: taskboard/app.py
modify: [Data: TaskboardApp._report_offer] (replace)
examples: (TC-7460) Acme → `workspace-<board slug>-portal-acme-2026-12-18.html`; offer `(<path>, clock + 10)`
examples: (TC-7462) `write_reports` raising `PermissionError` → None, the offer None

TaskboardApp.check_action
req: LLR-5982.8
in: str action; tuple parameters
out: bool? allowed
func: CHANGED: `PostmortemView` joins the screens that hold the seat: while it is on the stack, no seat action but `quit` and `command_palette` acts (it is not a text screen: `PALETTE_TEXT_SCREENS` unchanged)
module: taskboard/app.py
examples: (TC-7463) the postmortem on the stack, action `kanban_sort` → `False`; `postmortem` → `False`; `quit` → `True`

TaskboardApp._tick
req: LLR-5983.3
in: (none)
out: None
func: CHANGED: at a date change each `PostmortemView` on the stack gets `on_date_change(<new day>)`, beside each `PlanView`
module: taskboard/app.py
examples: (TC-7466) Initech open, the clock moved to `2026-12-19` → one more compile, «numbers to Sat Dec 19»

ProjectPicker.compose
req: LLR-5971.4
in: (none)
out: ComposeResult widgets
func: CHANGED: two title rows, «[b]Projects[/b]  —  e edit · x archive · d delete» and «m move to board · [b]r postmortem[/b] · esc close», then the `OptionList`
module: taskboard/modals.py
examples: (TC-7411) at 196×62 → both rows whole (`picker.title_widths` `42`, `42`)

ProjectPicker._project_line
req: LLR-5971.5
in: Project p
out: Text line
func: CHANGED: a completed project's line ends `  ·  ✓ r`, the `✓ r` in tone done
module: taskboard/modals.py
examples: (TC-7412) Portal Acme → «Portal Acme  ·  completed  ·  12 tasks  ·  ✓ r»; Sitio Initech → no chip (`picker.lines`)

ProjectPicker.action_postmortem
req: LLR-5971.1, LLR-5971.2, LLR-5971.3
in: (none)
out: None
func: NEW: `r` (binding added to `BINDINGS`): the highlighted project (`_current`); none → nothing; else `app.open_postmortem(project.id)`, the list kept under it
module: taskboard/modals.py
examples: (TC-7408) Acme highlighted → the stack main, list, postmortem
examples: (TC-7410) the board with no project → nothing, no notice

extract
req: LLR-5984.1, LLR-5984.2, LLR-5984.3, LLR-5984.4, LLR-5984.5
in: list boards; dict people; dict marks; date today; str? project = None
out: dict d
func: CHANGED: the top key `postmortem` = `postmortem_part(...)` for the scope, `None` when it has none; everything else unchanged
module: taskboard/report_html.py
examples: (TC-7469) the report fixture → `postmortem` `None`, top keys TC-3101's plus `postmortem`
examples: (TC-7470) R2's fixture, project `dev:p-acme` → kind «project», `html` with the `<h2>` `html.p-acme.h2`

postmortem_part
req: LLR-5984.2, LLR-5984.3, LLR-5984.4, LLR-5984.5, LLR-5984.6
in: list boards; date today; str? project
out: dict? part
func: NEW: per board at most one `history.read(path, every_kind=True)` and its calendar; one project with a stage → `{"kind": "project", "project": key, "html": section_html(pm, …)}`; all scope → `{"kind": "closed", "rows": [{"project": key, "html": closed_row_html(pm, …)}]}` for every completed or cancelled project, newest end first, or None; a raising compilation → that part's paragraph `copy.refuse_failed`
module: taskboard/report_html.py
examples: (TC-7472) R2's fixture, all scope → rows `closed_projects[*].project` (Acme, Campaña Globex, App móvil)
examples: (TC-7473) two boards, three closed projects → `2` reads, `3` compiles

section_html
req: LLR-5985.1, LLR-5985.2, LLR-5985.3, LLR-5985.4, LLR-5985.5, LLR-5985.6
in: Postmortem pm; str hue; Calendar cal; date today; str codes
out: str html
func: NEW: `<section id="s-postmortem">`: the `<h2>` and the sub-line, the six tiles, `_chart_svg`, the key, the stages table, the owners' bars and `_weeks_svg`, the roadblocks table, the slips table, the added table, the phase bars and the lead row, R2's notes as `pm-missing`; every board string `esc(_plain_line(...))`, constant tags only
module: taskboard/report_html.py
examples: (TC-7475) Acme → `html.p-acme.h2`, `html.p-acme.sub`
examples: (TC-7478) Acme → the tables' cells `html.p-acme.stage_rows`, `rb_rows`, `slip_rows`, `added_rows`
examples: (TC-7480) the hostile project → «<b>» and «[@click=quit]x» as text, no `on*` attribute

closed_row_html
req: LLR-5986.1
in: Postmortem pm; str board_name
out: str html
func: NEW: one `<tr>` of the closed head's cells from the summary: name, board, `<Mon D>`, `<planned> → <actual>`, delta, `<roadblocks> · <days open> wd open`, days silent, slips
module: taskboard/report_html.py
examples: (TC-7481) Acme → `closed_projects[0]` («Portal Acme», «Desarrollo», «Dec 11», «51 → 68», «+17», «4 · 26 wd open», `14`, `14`)

_chart_svg
req: LLR-5985.3
in: Postmortem pm; str hue; Calendar cal; date today
out: str svg
func: NEW: one inline SVG on the day scale of `axis_span`: a row per stage (plan dashed, actual in the hue within its size, `--soon` past it), a row per roadblock up to 50 (open line, silent spans, follow-up dots, ✓)
module: taskboard/report_html.py
examples: (TC-7477) Acme → `5` stage rows, `4` roadblock rows; the hostile project → `50` roadblock rows

## Entities

[Outside: R2 postmortem.py]
desc: R2's pure engine `compile_postmortem(board, records, project_id, cal, today) -> Postmortem`; R3 reads the fields of I-R3-1 by name and counts no working day; absent at d6d9681 (the examples run R2's mirror)

[Data: PostmortemView.pm]
desc: the compilation the postmortem paints; replaced only at the opening and at a date change
sequence:
  open: PostmortemView._compile wins → PostmortemView._paint
  resize: PostmortemView._paint
  dateChange: PostmortemView.on_date_change → PostmortemView._compile wins → PostmortemView._paint

[Data: PostmortemView.anchors]
desc: each section's first body row, from `body_rows`; `tab` / `⇧tab` read it

[Interface: KEYMAP seat]
desc: CHANGED: 77 rows; `seat.row` (`r`, `postmortem`, `Postmortem`, misc, `bar=False`, views kanban and gantt, the six search words) right after `p`
offers: (TC-7400) "r Postmortem" → TaskboardApp.action_postmortem

[Interface: postmortem key line]
desc: the postmortem's bottom row, `key_line(constants.key_pairs, W − 2)`, and its priority bindings
offers: (TC-7456) "esc Close" → PostmortemView.action_close
offers: (TC-7457) "tab / ⇧tab Next / previous section" → PostmortemView.action_section
offers: (TC-7458) "↑↓ pgup pgdn Scroll" → PostmortemView.action_scroll
offers: (TC-7460) "H Report with this section" → PostmortemView.action_report
offers: (TC-7461) "o Open it (10 s)" → PostmortemView.action_open_export

[Interface: P list title]
desc: CHANGED: the `P` list's two title rows; `r` bound on the list
offers: (TC-7408) "r postmortem" → ProjectPicker.action_postmortem

[Interface: workspace page]
desc: CHANGED (`report_workspace.py`): `SHELL` gains `<section id="s-postmortem" hidden></section>` before `s-gantt`; the script's `SECTIONS` starts with `postmortem` when `DATA.postmortem` is not null (the hash whitelist follows); a `renderPostmortem` sets the section from `DATA.postmortem` (a project part's `html`; a closed part: the constant heading «Closed projects», the constant table head, each row's `html`); `reduce()` keeps the part only for kept projects; the `pm-` CSS classes (light and dark from the page's variables)

[Data: App.screen_stack]
desc: CHANGED: `PostmortemView` holds the seat while on it

[Data: TaskboardApp._report_offer]
desc: the single-use `o` offer; `postmortem_report` sets it, `PostmortemView.action_open_export` clears it

[I/O: history.jsonl]
desc: read once per opening and once per date change by the postmortem; once per board per extraction by the `H` report

[I/O: reports folder]
desc: `<board dir>/reports/`; `H` on the postmortem writes one workspace file there

## Edges

[Interface: KEYMAP seat] ──▶ TaskboardApp.action_postmortem
[Outside: R2 postmortem.py] ──▶ PostmortemView._compile
[Outside: R2 postmortem.py] ──▶ postmortem_part
[I/O: history.jsonl] ──▶ PostmortemView._compile
[I/O: history.jsonl] ──▶ postmortem_part
PostmortemView._compile ──▶ [Data: PostmortemView.pm]
[Data: PostmortemView.pm] ──▶ PostmortemView._paint
PostmortemView._paint ──▶ [Data: PostmortemView.anchors]
[Data: PostmortemView.anchors] ──▶ PostmortemView.action_section
PostmortemView._paint ──▶ cols_for
PostmortemView._paint ──▶ head_text
PostmortemView._paint ──▶ legend_text
PostmortemView._paint ──▶ ruler_texts
PostmortemView._paint ──▶ body_rows
PostmortemView._paint ──▶ key_line
cols_for ──▶ axis_span
cols_for ──▶ gantt_axis
ruler_texts ──▶ gantt_ruler_texts
head_text ──▶ board_chip_text
body_rows ──▶ stage_rows
body_rows ──▶ roadblock_rows
body_rows ──▶ owner_rows
body_rows ──▶ entry_rows
body_rows ──▶ added_rows
body_rows ──▶ slip_rows
body_rows ──▶ phase_rows
body_rows ──▶ foot_row
stage_rows ──▶ project_cells
stage_rows ──▶ stage_cells
stage_rows ──▶ stage_chip
stage_rows ──▶ stage_right
stage_rows ──▶ note_rows
roadblock_rows ──▶ roadblock_cells
roadblock_rows ──▶ rule_row
owner_rows ──▶ owner_bar
entry_rows ──▶ kind_cells
slip_rows ──▶ slip_cells
phase_rows ──▶ phase_bar
stage_rows ──▶ row
stage_rows ──▶ gantt_field_text
roadblock_rows ──▶ _plain_line
roadblock_rows ──▶ fit
[Data: App.screen_stack] ──▶ TaskboardApp.check_action
TaskboardApp.action_postmortem ──▶ TaskboardApp._board_wide_refusal
TaskboardApp.action_postmortem ──▶ TaskboardApp.open_postmortem
ProjectPicker.action_postmortem ──▶ ProjectPicker._current
ProjectPicker.action_postmortem ──▶ TaskboardApp.open_postmortem
TaskboardApp.open_postmortem ──▶ PostmortemView._compile
PostmortemView.action_report ──▶ TaskboardApp.postmortem_report
TaskboardApp.postmortem_report ──▶ extract
TaskboardApp.postmortem_report ──▶ write_reports
TaskboardApp.postmortem_report ──▶ TaskboardApp._write_report
TaskboardApp.postmortem_report ──▶ [Data: TaskboardApp._report_offer]
[Data: TaskboardApp._report_offer] ──▶ PostmortemView.action_open_export
PostmortemView.action_open_export ──▶ TaskboardApp._open_report
TaskboardApp._tick ──▶ PostmortemView.on_date_change
when: the date changed since the last tick and a `PostmortemView` is on the stack
TaskboardApp._tick ──▶ PostmortemView.compose
when: the top screen holds a `#ribbon` (the postmortem's clock row)
extract ──▶ postmortem_part
postmortem_part ──▶ section_html
postmortem_part ──▶ closed_row_html
section_html ──▶ _chart_svg
write_reports ──▶ render
render ──▶ [Interface: workspace page]
