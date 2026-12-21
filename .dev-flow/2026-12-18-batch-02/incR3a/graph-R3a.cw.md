# Code-Wire prototype — incR3a (postmortem_view.py, app.py, keymap.py, modals.py) — the postmortem view

Only the differences from `graph-baseline-R3a.cw.md`, plus the new nodes the slice adds. TODAY
Friday 2026-12-18. Every value is read from `incR3a/examples/examples.json` (the run uses R2's
integrated engine on R2's fixture, `provenance.engine`; a value in parentheses is that run's, the
key wins). R2's engine is the baseline node `compile_postmortem`; R3a reads its fields by the
names of I-R3-1 as amended (`end_basis`, `StageRow.size_end`, `skipped_entries`,
`Phases.left_out`, the `Summary` totals) and counts no working day: no node of this graph takes a
`Calendar` to count with, and none calls `dates.add_workdays` (R-E3-B9-19). The names R3b imports
are marked *exported* and gathered in the entity `[Interface: R3a exports]` (R-E3-B9-17).

Every painter in `postmortem_view.py` returns a Rich `Text` built from pieces (`Text()`,
`append`, `Text.assemble`) — never a markup parser over a stored string — so the markup census
trusts each `-> Text` call with no new exemption (LLR-5981.4). The field's ground and the ruler are
the shipped `views.gantt_field_text` / `gantt_ruler_texts`, whose cells hold app glyphs only. The
examples below quote plain text; the tones are `tones`.

## Nodes

num
req: LLR-5974.4
in: int? n
out: str|int shown
func: NEW, exported: the None rule (E3-R3-4) — R2's `None` is `copy.unknown` (`—`), never the text `None`; `sgn` likewise writes `+n` / `-n` or `—`
module: taskboard/postmortem_view.py
examples: (TC-7429) `None` → «—»; `51` → `51` (`variants.head_unknown_plan_196x62` «plan — wd → actual 68 wd»)

end_mark
req: LLR-5974.6, LLR-5974.7, LLR-5973.4
in: Postmortem pm
out: str? basis
func: NEW: the basis that earns a `▼` and its legend words — `closed` or `last activity` on a closed project; None for an open project or the basis `today` (E3-R3-3)
module: taskboard/postmortem_view.py
examples: (TC-7491) Acme → `closed`; App móvil → `last activity` (`frames.p-app.end_basis`); Globex with basis `today` → None (`variants.basis_today_196x62`)

cols_for
req: LLR-5973.2, LLR-5973.6
in: int bw; Postmortem pm
out: tuple(Cols cols, GanttAxis ax, bool cut)
func: NEW: the tier by the body width (≥150: 26, 12, 7, right ≥40; ≥100: 24, 11, 7, 0; else 15, 7, 0, 0), gutters 4 with an end column else 3; the field = min(avail, need / k + 2) with avail = max(10, bw − columns − gutters − right_min) and k the smallest `GANTT_SCALES` holding the span; right = the rest, 0 under 12; the axis `views.gantt_axis(field, today, lo, hi, lo)`, or, when even 7 days a cell cannot hold the span, over [hi − (field × 7 − 8) days, hi] with `cut` true (E3-R3-12)
module: taskboard/postmortem_view.py
examples: (TC-7420) Acme, bw `195` → label `26`, chip `12`, field `101`, end `7`, right `45` (`frames.p-acme.196x62.cols`)
examples: (TC-7420) Acme, bw `79` → `15`, `7`, `51`, `0`, `0` (`frames.p-acme.80x24.cols`)
examples: (TC-7420) the two-year variant at bw `79` → cut, k `7`, w `54`, start `2025-12-08` (`variants.long_80x24.axis`)
examples: (TC-7424) Acme, bw `39` → field `10` at least (`frames.p-acme.40x12.cols`)

axis_span
req: LLR-5973.3
in: Postmortem pm
out: tuple(date lo, date hi, list[date] clipped)
func: NEW, exported: the earliest and latest of the end day, the start day, the summary's planned start and end, each stage's planned start, planned end, start and closed day, each roadblock's opened and resolved day, each added task's day; then the stage-end and project-due slip values within one span-width of that span (the others are `clipped`); less one day, plus two
module: taskboard/postmortem_view.py
examples: (TC-7421) Acme → `2026-09-06`, `2026-12-13`; Initech → `2026-11-01`, `2026-12-25` (its Diseño stage end moved to Dec 23)
examples: (TC-7421) Acme with a stage end typed `2062-11-13` → hi `2026-12-13`, clipped `2062-11-13` (`variants.slip_far_196x62`)

head_text
req: LLR-5974.1, LLR-5974.2, LLR-5974.3, LLR-5974.4, LLR-5974.7
in: Postmortem pm; Text chip; int width; date today
out: Text head
func: NEW: the board chip, `◆ POSTMORTEM · <name cut 40>`, the status piece by the end basis (`· <status> <Ddd Mon D>`, `· <status> — last activity <Ddd Mon D>`, `· <status> — closing day unknown`) or `· OPEN — numbers to <Ddd Mon D>`, ` · <Summary.tasks> tasks · <m> stages`; at the right the plan against actual from the summary (long, short) through `num` / `sgn`, `not started` for a not-started project, no percent with planned 0; drops the pieces in the order of LLR-5974.3 until it fits with 3 cells to spare
module: taskboard/postmortem_view.py
examples: (TC-7426) Acme at `196` → `frames.p-acme.196x62.head` («… completed Fri Dec 11 · 12 tasks · 5 stages … plan 51 wd → actual 68 wd · +17 wd (+33%)»)
examples: (TC-7491) App móvil at `196` → «… completed — last activity Mon Sep 7 …» (`frames.p-app.196x62.head`)
examples: (TC-7427) Initech at `196` → «OPEN — numbers to Fri Dec 18» … «plan 29 wd to Dec 11 · 34 wd so far»
examples: (TC-7428) Acme at `80` → `frames.p-acme.80x24.head` («… completed Fri Dec 11      51→68wd +17»)
examples: (TC-7429) Initech with no started stage → «plan 29 wd to Dec 11 · not started» (`variants.unstarted.initech_no_start.frames.196x62.head`)

legend_text
req: LLR-5974.5, LLR-5974.6
in: Postmortem pm; int width
out: Text legend
func: NEW: ` PLAN VS ACTUAL · plan = ` and the plan's source from the stage rows' `planned_from` (kept / stored, bold soon / mixed), then the full key and the `▼` piece of `end_mark` (`▼ closed`, `▼ last activity`, none), the short key or no key by fit
module: taskboard/postmortem_view.py
examples: (TC-7430) Acme → «the plan as kept»; App móvil → «the stages' dates as they are now (no plan was kept)»; one stage stored → `variants.legend_mixed_196x62`
examples: (TC-7431) Acme at `196` → «… ▽ plan end  ▼ closed»; App móvil → «… ▼ last activity»; Initech → no `▼`; at `80` → «… ╌ plan  ━ actual  ┅ past»; at `60` → no key

ruler_texts
req: LLR-5973.4
in: GanttAxis ax; Postmortem pm; Cols cols; int width; date today; bool cut
out: list[Text] rows
func: NEW: the shipped month and day rows on the axis with `▽` (mut) at the planned end's end cell, `▼` (bright) at the end day's end cell when `end_mark` gives a basis, `◂` (mut) on the first field cell when `cut`; `today <Ddd Mon D>` right-aligned in label + gutter + chip less one, in the accent
module: taskboard/postmortem_view.py
examples: (TC-7422) Acme at 196×62 → `frames.p-acme.196x62.ruler`; Initech → no `▼`; basis `today` → no `▼` (`variants.basis_today_196x62.ruler`); the two-year variant → `◂` (`variants.long_80x24.ruler`)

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

project_row_parts
req: LLR-5975.1, LLR-5974.4, LLR-5974.7
in: Postmortem pm; Cols cols
out: tuple(str chip, str end, str right)
func: NEW: closed → chip `<planned>→<actual>wd` (`num`), end chip `<Mon D>` when `end_mark` gives a basis else `—`, right part by the basis (`plan end <Mon D> · closed <±d> wd`, `… · last activity <±d> wd`, `… · <±d> wd to today`); not started → chip `not started` (or `—` under 11 cells), end `open`, right `not started · plan end <Mon D>`; open → `<actual>/<planned>wd`, `open`, `plan end <Mon D> · <actual> wd so far`
module: taskboard/postmortem_view.py
examples: (TC-7432) Acme → «51→68wd», «Dec 11», «plan end Nov 18 · closed +17 wd» (`frames.p-acme.196x62.body[0]`)
examples: (TC-7491) Globex with basis `today` → «—», «plan end Nov 13 · +9 wd to today» (`variants.basis_today_196x62.project_row`)
examples: (TC-7429) Initech not started → «not started», «open», «not started · plan end Dec 11»

project_cells
req: LLR-5975.1
in: GanttAxis ax; Postmortem pm; str hue
out: list[tuple[str, str]] cells
func: NEW: the planned span `╌` (mut); the actual start → end `─` in the hue up to the planned end's cell, `┄` (soon) past it; `●` on the start; `┤` on a closed project's end (soon when past the plan), `▶` on an open project's; no actual for a not-started project
module: taskboard/postmortem_view.py
examples: (TC-7432) Acme → `frames.p-acme.196x62.body[0]`'s field; Initech → its `▶` on Dec 18

stage_chip
req: LLR-5975.2
in: StageRow stage; int width; int? so_far = None
out: Text chip
func: NEW: `<planned>→<actual>wd` and ` +d` / ` -d` / ` =` (the actual = R2's actual days, or its days so far for an active stage); only the sign part under 10 cells; `<planned>wd` with no actual; `—→<actual>wd` with no planned size
module: taskboard/postmortem_view.py
examples: (TC-7433) `formats.chips` («  10→13wd +3», «     5→5wd =», «    9→7wd -2», «     +3», «         5wd», «       —→6wd»); Initech's Diseño, so far `24` → «19→24wd +5»

stage_cells
req: LLR-5975.3
in: GanttAxis ax; StageRow stage; date end; str hue
out: list[tuple[str, str]] cells
func: NEW: the planned span `╌` with `╶` `╴` ends (mut); `┣` on the start, `━` in the hue through the end cell of R2's `stage.size_end` (every actual cell when it is None), `┅` (soon) past it, `┫` on the closed day (soon past the size) or `▶` bold hue at `end` for an active stage; it takes no calendar (R-E3-B9-19)
module: taskboard/postmortem_view.py
examples: (TC-7434) `formats.stage_past` (size end `2026-10-09`) → `formats.stage_past.cells`; no size end → `formats.stage_past_no_size_end`; `formats.stage_active.cells`

per_stage
req: LLR-5975.4
in: Postmortem pm; Board board
out: tuple(dict rbs, dict slips, dict added)
func: NEW, exported: per stage id — roadblocks by `stage_id`; the dates moved later (`SlipRow.slips`) of a stage end by its `ref_id` and of a task due by the task's stage today; added tasks by the task's stage today (`models.task_stage`); a task that left the project or its stage counts on no stage (E3-R3-11)
module: taskboard/postmortem_view.py
examples: (TC-7435) a03 in Diseño, a09 in Desarrollo → slips `s2` `3`, added `s3` `1`; a09 out of its stage → added empty, the section's `4` unchanged (`variants.tally_today`)

stage_right
req: LLR-5975.4
in: StageRow stage; int? shift; int slips; int added; int rbs
out: Text right
func: NEW: `still open` (active) or R2's `why` (no actual), `started <n> wd late` (`shift` > 0; `stage_rows` passes the row's own `start_shift`, then the counts in the code's order `slips`, `added`, `rbs`: R-E4-B9-I8), `▲ <n>`, `<n> slip(s)`, `+<n> added`, joined by ` · `
module: taskboard/postmortem_view.py
examples: (TC-7435) start shift `8`, 1, 1, 1 → `formats.start_shift_right` («started 8 wd late · ▲ 1 · 1 slip · +1 added»)

stage_rows
req: LLR-5975.1, LLR-5975.4, LLR-5981.1
in: Ctx x
out: list[Text] rows
func: NEW: `x` is the one `Ctx` that `body_rows` builds per paint (`pm`, `board`, `cols`, `ax`, `bw`, the project's `hue`, the board's `cal`, and `ground`: the axis's guides and weekends, worked out once; R-E4-B9-I8); R2's stage notes as note rows, the project row (`project_row_parts`, `project_cells`), one row per stage in R2's order with its chip, cells, end chip (`<Mon D>` / `so far` / `—`) and right part from `per_stage`
module: taskboard/postmortem_view.py
examples: (TC-7435) Acme at 196×62 → `frames.p-acme.196x62.body[0..5]` (Desarrollo «… ▲ 1 · 2 slips»)

roadblock_cells
req: LLR-5976.3
in: GanttAxis ax; RoadblockRow rb; date end
out: list[tuple[str, str]] cells
func: NEW: `─` (over) opened → resolved or end; `┄` (bold over) over each silent span; `•` (ink) on each follow-up day; `▲` (bold over) on the opened day; on the last cell `✓` (bold done) resolved, `▶` (bold over) not
module: taskboard/postmortem_view.py
examples: (TC-7438) `formats.roadblock` → cells `formats.roadblock.cells`; opened `18`, follow-ups `19`, `24`, silent `26`–`29`, resolved `30`

owner_label
req: LLR-5976.2
in: str? handle
out: str label
func: NEW, exported: `@<plain line of the handle>`, or `copy.no_owner_label` with none
module: taskboard/postmortem_view.py
examples: (TC-7437) `maria` → «@maria»; None → «no owner»

roadblock_rows
req: LLR-5976.1, LLR-5976.2, LLR-5976.5, LLR-5981.2
in: Ctx x
out: list[Text] rows
func: NEW: `x` is `body_rows`' `Ctx` (R-E4-B9-I8); the ROADBLOCKS rule from `Summary.roadblocks`, `days_open`, `days_silent` (E3-R3-9), the still-open count and the key; R2's notes; one row per roadblock (at most 50, then the "more" line): ` ▲ <text>`, `<days open>wd`, the cells, the end chip, `owner_label` · stage · `<n> wd silent`; `   no roadblock was logged` with none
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
in: Ctx x
out: list[Text] rows
func: NEW: `x` is `body_rows`' `Ctx` (R-E4-B9-I8); the BY OWNER rule; one row per owner in R2's order (at most 50): the label, `<n> block(s)` (the count alone under 10 cells), the bar at max(1, min(2, field // top)) cells a day, `<d> wd open · <s> wd without follow-up · <n> open`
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
in: Ctx x
out: list[Text] rows
func: NEW: `x` is `body_rows`' `Ctx` (R-E4-B9-I8); the ENTRIES BY KIND rule (total, `1 week` / `<n> weeks`, tallest); R2's notes; one row per kind in R2's order with its total chip, cells and `<total> <label> · busiest week <Mon D>`
module: taskboard/postmortem_view.py
examples: (TC-7441) Acme → «15 in 14 weeks»; Initech → «1 in 1 week»

added_rows
req: LLR-5978.1, LLR-5978.2, LLR-5978.3, LLR-5981.2
in: Ctx x
out: list[Text] rows
func: NEW: `x` is `body_rows`' `Ctx` (R-E4-B9-I8); the ADDED AFTER THE START rule (`Summary.unforeseen` of `Summary.tasks`, share, `after <Ddd Mon D>`), R2's notes, one row per added task (at most 50): ` + <title>` (`(deleted task)`), `+` bold bright on its added day, `<Mon D>`, `<its stage today> · moved in`; `   no task was added after the start` with none
module: taskboard/postmortem_view.py
examples: (TC-7443) Acme → «── ADDED AFTER THE START · 4 of 12 tasks (33%) · after Mon Sep 7 ──…»

slip_name
req: LLR-5979.2
in: str scope; str? title
out: str name
func: NEW, exported: the title, or with none `copy.removed_stage` for a stage end and `copy.deleted` otherwise (E3-R3-13)
module: taskboard/postmortem_view.py
examples: (TC-7447) scope `stage`, None → «(removed stage)»; scope `task`, None → «(deleted task)»

slip_cells
req: LLR-5979.2
in: GanttAxis ax; tuple values
out: list[tuple[str, str]] cells
func: NEW: `◇` (mut) on the first value, `╌` (soon) to the last, `◆` (soon) on each value between, `◆` bold soon on the last; a value off the field on its edge cell as `◂` / `▸` (soon)
module: taskboard/postmortem_view.py
examples: (TC-7447) `formats.slip.values` → `formats.slip.cells` (cells `66`, `73`, `79`, `80`); `formats.slip_far` → `▸` on the last cell

slip_rows
req: LLR-5979.1, LLR-5979.2, LLR-5981.2
in: Ctx x
out: list[Text] rows
func: NEW: `x` is `body_rows`' `Ctx` (R-E4-B9-I8); the DATE SLIPS rule (`<slips> dates moved later, <rows> items`, the project's due `<n>× (+<d> wd)`, or `no data`), R2's notes, one row per slip (at most 50): `slip_name` (bold bright for the project's due), `+<days>wd`, the cells, `<Mon D>` of the last value, `<scope words> · <n>× · <values joined by →>` cut with `…`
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
in: Ctx x
out: list[Text] rows
func: NEW: `x` is `body_rows`' `Ctx`; the phases are `x.board.phases` (R-E4-B9-I8); the PHASE LEAD TIMES rule and key; R2's notes; one row per R2 phase row (chip `<median>wd` or `—`, the bar, `<n> tasks · p90 <p> · max <m> · <n> still in it`, the first phase's note); the lead row `lead time  <phases[1]> → <phases[-1]>` when R2's lead count > 0
module: taskboard/postmortem_view.py
examples: (TC-7450) Acme → «lead time  Doing → Done» chip «8wd»; lead count `0` → `variants.lead_count_0_rows`

note_rows
req: LLR-5981.1
in: tuple notes; int bw
out: list[Text] rows
func: NEW: each R2 note as `   ◌ <note plain line>` in soon
module: taskboard/postmortem_view.py
examples: (TC-7451) Acme's unforeseen note → «   ◌ 1 task has no known added day»

foot_rows
req: LLR-5981.3
in: tuple codes; int reader_skipped; bool unreadable; Postmortem pm; int bw
out: list[Text] rows
func: NEW: `copy.foot` with the calendar codes joined by `, `; then, when any is not 0, `   ◌ ` and each count once, pluralised, joined by ` · `: the reader's skipped lines (or `the history could not be read` when the reader gave no record and skipped ≥ 1), R2's `skipped_records`, `skipped_entries`, `Phases.left_out` (E3-R3-10); each row cut with `…`
module: taskboard/postmortem_view.py
examples: (TC-7453) Acme, reader `3` → `skipped_foot` («   ◌ 3 history lines skipped · 2 history records out of the calendar's reach»); Hostil → `variants.foot.hostil.line`; unreadable → `variants.foot.unreadable`

body_rows
req: LLR-5973.1, LLR-5982.2
in: Postmortem pm; Board board; Cols cols; GanttAxis ax; int bw; int reader_skipped; bool unreadable
out: tuple(list[Text] rows, dict[str, int] anchors)
func: NEW: the seven sections in `constants.sections` order, a blank row before each but the first, then a blank row and the foot rows; `anchors` = each section's first row
module: taskboard/postmortem_view.py
examples: (TC-7457) Acme at 196×62 → anchors `frames.p-acme.196x62.anchors` (stages `0`, roadblocks `7`, owners `13`, entries `18`, added `25`, slips `32`, phases `45`)

PostmortemView.__init__
req: LLR-5970.1, LLR-5971.1
in: str project_id; str board_path; Postmortem pm; int reader_skipped
out: None
func: NEW: holds the project id, the open board's path and the compilation `open_postmortem` made; its `BINDINGS` are generated from `PM_KEYS` (one list with the key line and the `?` window)
module: taskboard/postmortem_view.py
modify: [Data: PostmortemView.pm] (replace)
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
func: NEW: one `history.read(board_path, every_kind=True)` and one `compile_postmortem(board, records, project_id, models.board_calendar(board), today)`; keeps the reader's skipped count and whether it gave no record
module: taskboard/postmortem_view.py
modify: [Data: PostmortemView.pm] (replace)
examples: (TC-7405) an unreadable history → records `[]` passed (never `None`), skipped `1`, the foot `variants.foot.unreadable`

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
func: NEW: from the held compilation and the size: `cols_for`, `head_text`, `legend_text`, `ruler_texts`, `body_rows` (keeps the anchors), `key_line(KEY_PAIRS, W − 2)`; reads no file, compiles nothing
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
req: LLR-5983.3, LLR-5983.6
in: date today
out: None
func: NEW: `_compile(today)` guarded as opening is (E5-B9-7, LLR-5983.6): a compilation that raises → one notice `copy.refuse_failed` with the class name (titled `copy.title`, warning, `markup=False`), the held compilation and its day kept, nothing leaving the timer callback; else `today` is the view's day; then `_paint`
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
examples: (TC-7457) Acme at 194×29, `tab` ×4 → offset `anchors.added`; `tab` ×5 → `max_scroll` (clamped); Initech `⇧tab` → its `max_scroll`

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
examples: (TC-7490) Acme → one workspace file `workspace-desarrollo-portal-acme-2026-12-18.html`

PostmortemView.action_open_export
req: LLR-5982.6
in: (none)
out: None
func: NEW: `o`: the presentation's rule — opens the app's live offer once and clears it
module: taskboard/postmortem_view.py
modify: [Data: TaskboardApp._report_offer] (clear)
examples: (TC-7461) an offer 3 s old → `_open_report(<path>)` once

PostmortemView.action_keys
req: LLR-5982.9
in: (none)
out: None
func: NEW: `?`: pushes `PostmortemKeys` over the postmortem (E3-R3-6 point 1)
module: taskboard/postmortem_view.py
examples: (TC-7492) Acme, `?` → the window `keys_window`, the postmortem under it

PostmortemKeys.compose
req: LLR-5982.9
in: (none)
out: ComposeResult widgets
func: NEW: a ModalScreen, generated from `PM_KEYS` like `PresentKeys`: `POSTMORTEM KEYS`, one line `<show padded to 18><does>` per row, `? / esc close`; its own bindings `escape,question_mark,q` → dismiss
module: taskboard/postmortem_view.py
examples: (TC-7492) → `keys_window` (7 rows: esc, ⇥ ⇧⇥, ↑↓ j k pgup pgdn, H, o, ?)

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
in: str project_id; bool from_list = False
out: None
func: NEW: refuses a project with no stage (`copy.refuse_no_stages`, or `copy.refuse_no_stages_list` from `P`'s list); reads and compiles before the push (`PostmortemView._compile`'s rule); a raising compilation → `copy.refuse_failed` with the class name, R2's `None` → with `copy.no_compilation`, and nothing pushed; else pushes the postmortem over the current screen
module: taskboard/app.py
examples: (TC-7406) the engine raising `ValueError` → `copy_examples.refuse_failed_value`, the stack unchanged
examples: (TC-7409) from the list, «Portal Globex» stageless → `copy_examples.refuse_no_stages_list_globex`

TaskboardApp.postmortem_report
req: LLR-5982.5, LLR-5982.7
in: str project_id
out: Path? first
func: NEW: the open board's lane by `PresentScreen._deck_lane`'s rule (registry id, name, colour, or the label); `report_html.extract([lane], people, marks, today, project="<board key>:<project id>")` (no new argument; the section comes with R3b); `_write_report(lambda: write_reports(d, ("workspace",), <board dir>/reports, today), folder)`; sets the `o` offer for 10 s when a path comes back
module: taskboard/app.py
modify: [Data: TaskboardApp._report_offer] (replace)
examples: (TC-7490) Acme → `workspace-desarrollo-portal-acme-2026-12-18.html`; offer `(<path>, clock + 10)`
examples: (TC-7462) `write_reports` raising `PermissionError` → None, the offer None

TaskboardApp.check_action
req: LLR-5982.8
in: str action; tuple parameters
out: bool? allowed
func: CHANGED: a new clause BEFORE the early return of `agenda_all` / `people_directory` / `marks_manager` / `added_list` / `capture`: while a `PostmortemView` is on the stack, no seat action but `quit` and `command_palette` acts (R-E3-B9-20); the postmortem's own bindings are screen bindings and are not seat actions; it is not a text screen (`PALETTE_TEXT_SCREENS` unchanged)
module: taskboard/app.py
examples: (TC-7463) the postmortem on the stack, action `agenda_all` → `False`; `capture` → `False`; `kanban_sort` → `False`; `postmortem` → `False`; `quit` → `True` (`seat.held_keys`, `seat.held_named`)

TaskboardApp.palette_run
req: LLR-5972.3, LLR-5982.8
in: str action
out: None
func: CHANGED: over `P`'s list (`ProjectPicker` on top) the `r` row runs the list's `action_postmortem`; while a `PostmortemView` is on the stack, `q` alone runs (its quit question kept), the `H`, `o` and `?` rows refuse with `copy.palette_own` (`seat.palette_own.<action>`), every other row with `refuse_screen`; the rest unchanged
module: taskboard/app.py
examples: (TC-7415) `P`, Acme highlighted, the `r` row → the postmortem over the list
examples: (TC-7463) over the postmortem, the `H` row → «On the postmortem, H writes this project's report.»; the `A` row → «All boards works on the board — esc leaves this screen first.»

TaskboardApp._tick
req: LLR-5983.3
in: (none)
out: None
func: CHANGED: at a date change each `PostmortemView` on the stack gets `on_date_change(<new day>)`, beside each `PlanView`
module: taskboard/app.py
examples: (TC-7466) Initech open, the clock moved to `2026-12-19` → one more compile, «numbers to Sat Dec 19»

works_in
req: LLR-5972.2, LLR-5972.4
in: Key key
out: tuple(str views, str keys)
func: CHANGED: `<views>` is the join of the row's views in the view keys' order followed by the row's `Key.also` place when it names one; `<keys>` unchanged (LLR-5903.7 amended)
module: taskboard/keymap.py
examples: (TC-7414) the `r` row → («Gantt, Kanban or the P list», «3 or 4»): `seat.palette_help`, `seat.palette_refuse_view`

ProjectPicker.compose
req: LLR-5971.4
in: (none)
out: ComposeResult widgets
func: CHANGED: two title rows in ONE `Label` (`modal-title`, the rows joined by `\n`, so no margin falls between them; the R3 integration's row 8), «[b]Projects[/b]  —  e edit · x archive · d delete» and «m move to board · [b]r postmortem[/b] · esc close», then the `OptionList`
module: taskboard/modals.py
examples: (TC-7411) at 196×62 → both rows whole (`picker.title_widths` `42`, `42`)

ProjectPicker._project_line
req: LLR-5971.5
in: Project p
out: Text line
func: CHANGED: a completed project's line that has a stage ends `  ·  ✓ r`, the `✓ r` in tone done
module: taskboard/modals.py
examples: (TC-7412) Portal Acme → «Portal Acme  ·  completed  ·  12 tasks  ·  ✓ r»; Sitio Initech → no chip (`picker.lines`); a stageless completed project → `picker.stageless_completed_line`

ProjectPicker.action_postmortem
req: LLR-5971.1, LLR-5971.2, LLR-5971.3
in: (none)
out: None
func: NEW: `r` (binding added to `BINDINGS`): the highlighted project (`_current`); none → nothing; else `app.open_postmortem(project.id, from_list=True)`, the list kept under it
module: taskboard/modals.py
examples: (TC-7408) Acme highlighted → the stack main, list, postmortem
examples: (TC-7410) the board with no project → nothing, no notice

## Entities

[Data: PostmortemView.pm]
desc: the compilation the postmortem paints; replaced only at the opening and at a date change
sequence:
  open: TaskboardApp.open_postmortem → PostmortemView._compile wins → PostmortemView._paint
  resize: PostmortemView._paint
  dateChange: PostmortemView.on_date_change → PostmortemView._compile wins → PostmortemView._paint

[Data: PostmortemView.anchors]
desc: each section's first body row, from `body_rows`; `tab` / `⇧tab` read it

[Interface: KEYMAP seat]
desc: CHANGED: 77 rows; `Key` gains the field `also` (`""` by default); `seat.row` (`r`, `postmortem`, `Postmortem`, misc, `bar=False`, views kanban and gantt, `also` «the P list», the six search words) right after `p`
offers: (TC-7400) "r Postmortem" → TaskboardApp.action_postmortem

[Interface: postmortem key line]
desc: the postmortem's bottom row `key_line(KEY_PAIRS, W − 2)`, its bindings and its `?` window, all generated from `PM_KEYS` (`constants.pm_keys`)
offers: (TC-7456) "esc Close" → PostmortemView.action_close
offers: (TC-7457) "⇥ ⇧⇥ Section" → PostmortemView.action_section
offers: (TC-7458) "↑↓ j k pgup pgdn Scroll" → PostmortemView.action_scroll
offers: (TC-7490) "H Report" → PostmortemView.action_report
offers: (TC-7461) "o Open" → PostmortemView.action_open_export
offers: (TC-7492) "? Keys" → PostmortemView.action_keys

[Interface: P list title]
desc: CHANGED: the `P` list's two title rows; `r` bound on the list
offers: (TC-7408) "r postmortem" → ProjectPicker.action_postmortem

[Interface: R3a exports]
desc: the pure names of `postmortem_view.py` R3b imports and never re-implements (R-E3-B9-17, E3-R3-8): `axis_span`, `per_stage`, `num`, `sgn`, `owner_label`, `slip_name`, `baseline`, `stage_names`, `task_stage`, `COPY` (`refuse_failed`, `no_compilation`, `deleted`, `removed_stage`, `unknown`, `not_started`, `no_owner_label`, `moved_in`), `SCOPE_WORDS`, `KIND_LABEL`, `ROW_CAP`

[Data: App.screen_stack]
desc: CHANGED: `PostmortemView` holds the seat while on it, the five screen actions included

[Data: TaskboardApp._report_offer]
desc: the single-use `o` offer; `postmortem_report` sets it, `PostmortemView.action_open_export` clears it

[I/O: history.jsonl]
desc: read once per opening and once per date change by the postmortem

[I/O: reports folder]
desc: `<board dir>/reports/`; `H` on the postmortem writes one workspace file there

## Edges

[Interface: KEYMAP seat] ──▶ TaskboardApp.action_postmortem
[Interface: KEYMAP seat] ──▶ works_in
PostmortemView._compile ──▶ compile_postmortem
PostmortemView._compile ──▶ read
[I/O: history.jsonl] ──▶ PostmortemView._compile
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
head_text ──▶ board_chip_text
head_text ──▶ num
head_text ──▶ end_mark
legend_text ──▶ end_mark
ruler_texts ──▶ gantt_ruler_texts
ruler_texts ──▶ end_mark
body_rows ──▶ stage_rows
body_rows ──▶ roadblock_rows
body_rows ──▶ owner_rows
body_rows ──▶ entry_rows
body_rows ──▶ added_rows
body_rows ──▶ slip_rows
body_rows ──▶ phase_rows
body_rows ──▶ foot_rows
stage_rows ──▶ project_row_parts
stage_rows ──▶ project_cells
stage_rows ──▶ stage_cells
stage_rows ──▶ stage_chip
stage_rows ──▶ stage_right
stage_rows ──▶ per_stage
stage_rows ──▶ note_rows
stage_rows ──▶ row
stage_rows ──▶ gantt_field_text
project_row_parts ──▶ num
project_row_parts ──▶ end_mark
per_stage ──▶ task_stage
added_rows ──▶ task_stage
roadblock_rows ──▶ roadblock_cells
roadblock_rows ──▶ rule_row
roadblock_rows ──▶ owner_label
roadblock_rows ──▶ _plain_line
roadblock_rows ──▶ fit
owner_rows ──▶ owner_bar
entry_rows ──▶ kind_cells
slip_rows ──▶ slip_cells
slip_rows ──▶ slip_name
phase_rows ──▶ phase_bar
axis_span ──▶ [Interface: R3a exports]
per_stage ──▶ [Interface: R3a exports]
num ──▶ [Interface: R3a exports]
owner_label ──▶ [Interface: R3a exports]
slip_name ──▶ [Interface: R3a exports]
[Data: App.screen_stack] ──▶ TaskboardApp.check_action
TaskboardApp.palette_run ──▶ TaskboardApp.check_action
TaskboardApp.palette_run ──▶ refuse_screen
TaskboardApp.palette_run ──▶ ProjectPicker.action_postmortem
help_line ──▶ works_in
refuse_view ──▶ works_in
TaskboardApp.action_postmortem ──▶ TaskboardApp._board_wide_refusal
TaskboardApp.action_postmortem ──▶ TaskboardApp.open_postmortem
ProjectPicker.action_postmortem ──▶ ProjectPicker._current
ProjectPicker.action_postmortem ──▶ TaskboardApp.open_postmortem
TaskboardApp.open_postmortem ──▶ PostmortemView._compile
TaskboardApp.open_postmortem ──▶ PostmortemView.__init__
PostmortemView.action_keys ──▶ PostmortemKeys.compose
PostmortemView.action_report ──▶ TaskboardApp.postmortem_report
TaskboardApp.postmortem_report ──▶ extract
TaskboardApp.postmortem_report ──▶ write_reports
TaskboardApp.postmortem_report ──▶ TaskboardApp._write_report
TaskboardApp.postmortem_report ──▶ [Data: TaskboardApp._report_offer]
[Data: TaskboardApp._report_offer] ──▶ PostmortemView.action_open_export
PostmortemView.action_open_export ──▶ TaskboardApp._open_report
TaskboardApp._write_report ──▶ [I/O: reports folder]
TaskboardApp._tick ──▶ PostmortemView.on_date_change
when: the date changed since the last tick and a `PostmortemView` is on the stack
TaskboardApp._tick ──▶ PostmortemView.compose
when: the top screen holds a `#ribbon` (the postmortem's clock row)
