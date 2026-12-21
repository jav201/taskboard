# Code-Wire baseline — incR0b — the 80×24 drawing and a roadblock's silent days as the code stands (489c32c)

Split from `incR0/graph-baseline-R0.cw.md` at E3 (R-E3-B9-1): the help's columns, the one
stage-bar drawing and the Plan's widths stay here; the palette and the legends moved to
`incR0a/graph-baseline-R0a.cw.md`. Added at E3: the Plan's task branch (E3-R0-8), its BOARD rows
(E3-R0-7), and every place a roadblock's days without follow-up are counted and painted — the
tray and the stage gantt (E3-R0-2, E3-R0-4). TODAY is Friday 2026-12-18 (the stage gantt cases on
Monday 2026-12-21, `stage.today`). Every example is read from `incR0b/examples/examples.json`.

## Nodes

HelpModal.compose
req: LLR-5909.1, LLR-5909.2
in: (none)
out: ComposeResult
func: the title; two columns side by side — Usage (48 cells) and the right column (Legend lines as `_HelpLine`, clipped at a word boundary with `…`; the Example and its meaning as plain `Label`s, cut by the column) — then the Keys band, then the pinned foot (the Global line, the hint `m full map · ? palette · esc/q closes`)
module: taskboard/modals.py
examples: (TC-7040) kanban at 80×24 → right column 21 cells, `help.kanban@80x24.legend_cut` (`▐  project band, by…`, `▊  a task card, in…`, `==  normal priority,…`)
examples: (TC-7041) kanban at 196×62 → the meaning cut to `… · 3d in phase · 2 wa`

HelpModal._fit_keys
req: LLR-5909.1
in: (none)
out: None
func: on mount and resize, lays the Keys band and the Global line out at the box's measured content width
module: taskboard/modals.py
examples: (TC-7043) content width 103 at 194×29 → side by side, the pinned foot at `help.kanban@194x29.pinned_foot_rows`

legend_entries
req: LLR-5909.1
in: str mode; Board board; date? today
out: list[tuple[str, str]]
func: the view's Legend lines; one per drawn milestone class reads `<name> · a milestone class` (`views.py:10936`), the only line with stored text
module: taskboard/views.py
examples: (TC-7038) the fixture boards hold no class: `help.*.widest_legend` equals `help.*.widest_fixed_legend`

_stage_cells
req: LLR-5907.1, LLR-5907.2, LLR-5907.3, LLR-5907.4, LLR-5907.5
in: GanttAxis ax; stage; str tone; date? today; str? state; str fill = "━"
out: list[tuple[str, str]]
func: `┣` at the start cell, `fill` through the plan-end cell, `┫` there (a one-cell span: the `┫` overwrites the `┣`); the overrun `┅` and a `soon` `┫` from the cell after the plan end through the closed day; `◂`/`▸` at the edges; the today column blank when `a < tc ≤ b`
module: taskboard/views.py
examples: (TC-7031) `bar_units.mid` → `........┫...........`
examples: (TC-7033) `bar_units.overrun_far` → `........┫┅┅┅┫.......`

stage_cells
req: LLR-5907.1, LLR-5907.6
in: GanttAxis ax; date start; date end; str tone; date today; str fill = "━"; date? closed = None
out: list[tuple[str, str]]
func: a `Stage` stub over `_stage_cells`; the Plan's stage rows, its solo slots and its BOARD rows draw through it
module: taskboard/views.py
examples: (TC-7031) the Plan at 80×24, `Lanzamiento 2` → `plan_80x24.typed.lanzamiento_before`

plan_widths
req: LLR-5908.1
in: int width
out: PlanWidths
func: field 34/30/24 and chip 10/9/7 by width ≥ 150 / ≥ 100 / less; end 7 from 100 else 6; the gantt field the rest after three gutters, at least `GANTT_MIN`
module: taskboard/plan_view.py
examples: (TC-7036) 80 → `plan_80x24.widths_shipped` (`[24, 7, 6, 40]`)

line_row
req: LLR-5907.7, LLR-5908.2
in: int line_no; PlanReading reading; GanttAxis ax; str hue; PlanWidths widths; date today; bool cursor
out: Text
func: one Plan bar row by the line's kind; a stage through `stage_cells`; a task's `╶─╴` on its own cells (a one-cell task: `╶` then `╴` into the same cell, so a lone `╴`); the deadline row's chip is `views.fit("deadline", widths.chip, "right")`
module: taskboard/plan_view.py
examples: (TC-7037) at 80×24 → `plan_80x24.deadline.deadline_row_before` (`deadli…`)
examples: (TC-7075) a task under `Lanzamiento 2` → `plan_80x24.task.task_before` (a lone `╴`)

board_rows
req: LLR-5907.6
in: Board board; str project_id; GanttAxis ax; PlanWidths widths; date today; int width
out: list[Text]
func: one row per other project with a stage not done: every stage through `stage_cells`, laid on one row, a later stage overwriting any cell that is not blank
module: taskboard/plan_view.py
examples: (TC-7074) `board_rows.one_cell_then_next.shipped` → `...┣━━┫┫┣━━┫........`

open_roadblocks
req: LLR-5960.6
in: Project project; date today
out: tuple[Roadblock, ...]
func: each open roadblock with its `next` and `silent_days` = `(today - next).days` while `next` is before TODAY and nothing was written since, else None (LLR-5712.2): calendar days, and the test of who is silent
module: taskboard/entries.py
examples: (TC-7060) `next` Mon 2026-12-07 on Fri 2026-12-18 → 11 (`wd.mon_to_fri.calendar_days`)

live_groups
req: LLR-5960.1, LLR-5960.4, LLR-5960.6
in: list lanes; date today
out: LiveGroups
func: over `notice_lanes`' `(name, colour, board | None, state)`: a bad lane → `BadBoard`; each unarchived project's open roadblocks without follow-up → G1 `LiveRow`s carrying `silent_days` (calendar), due today → G2; each lane holds its own `Board`
module: taskboard/tray.py
examples: (TC-7065) the tray boards → 3 G1 rows (`tray.rows`, `tray.g1_count_shipped`)

_roadblock_lines
req: LLR-5960.2, LLR-5960.3
in: LiveRow x; str kind; int w; bool on
out: list[PanelLine]
func: `▲ <text>` with `f"{x.silent_days}d silent"` at the right end in `over` (G1), the second line, and the expanded detail under the cursor
module: taskboard/tray.py
examples: (TC-7061) `tray.panel_shipped` → `▲ El proveedor no entrega la API de pagos   3d silent`

stage_gantt
req: LLR-5961.6
in: Board board; StageScope scope; sel; date? today; int width; int height
out: tuple[Text, dict]
func: the stage gantt's frame; reads each active project once (`_stage_proj`) and draws the LOG band (`_log_rows`), OPEN ROADBLOCKS (`_roadblock_rows`) and the THREAD (`_thread_lines`); no calendar is built for the roadblocks
module: taskboard/views.py
examples: (TC-7073) on `stage.today` the silent roadblock reads `6d` in its three seats (`stage.calendar_days`)

_log_rows
req: LLR-5961.1
in: projs; GanttAxis ax; geo; int label_w; int chip_w; int w; sel; date today
out: list[str]
func: the LOG band; an open roadblock's lane chip reads `f"{rb.silent_days}d"` in `over` bold while silent, else `open`
module: taskboard/views.py
examples: (TC-7068) `stage.silent_rows_before.196x59` → the lane ends `6d`

_roadblock_row
req: LLR-5961.2, LLR-5961.3
in: _StageProj sp; Roadblock rb; int width; int owner_w; bool selected; date today; people
out: str
func: one OPEN ROADBLOCKS row; the silent follow-up cell ` NO FOLLOW-UP · <silent_days>d `, fitted to 31 cells (19 below 100 columns, which cuts a two-digit count: ` NO FOLLOW-UP · 12…`); the open age `since <date> · <age>d`
module: taskboard/views.py
examples: (TC-7069) `stage.no_follow_up_before.196x59` → `NO FOLLOW-UP · 6d  was Dec 15`
examples: (TC-7070) `stage.narrow_cell.12.shipped_cell_19` → ` NO FOLLOW-UP · 12…`

_thread_lines
req: LLR-5961.4
in: projs; sel; int width; int height; date today; people
out: list[str]
func: the THREAD; while silent `◇ follow-up was due · nothing written since · <silent_days> days`
module: taskboard/views.py
examples: (TC-7071) `stage.thread_before.196x59` → `… nothing written since · 6 days`

present_entry_tail
req: LLR-5961.5
in: Project project; Entry entry; date today; ctx = None
out: str
func: a roadblock's plain tail for the LOG block of views 1/2/3 and the `x` deck: ` · NO FOLLOW-UP · <silent_days>d` while silent; `present_entry_row` paints that token reverse `over` when the clip leaves it whole; `_entry_ctx` holds the open roadblocks and the stage names, no calendar
module: taskboard/views.py
examples: (TC-7072) `stage.log_block_before.196`, `stage.deck_before` → `… · NO FOLLOW-UP · 6d`

## Entities

[Data: Board.settings.calendar]
in: dict?
desc: the board's calendar setting (weekend, countries, add, drop, counters); `models.board_calendar(board)` reads it leniently (a setting that does not read gives the MX+US default); the tray and the stage gantt do not read it for a roadblock today

[Interface: models._workdays_between]
desc: the arithmetic working-day count (weekdays in the range minus the calendar's holidays in it, LLR-5416.1), equal to the per-day `dates.workdays_between`; used by the board's counters, never by a roadblock
offers: (TC-7064) "0001-01-02 → 2026-12-18 in 1.3e-05 s" → open_roadblocks

[Data: TaskboardApp.screen_stack]
in: list[Screen]
desc: the help (`HelpModal`) on top while `?` is open

## Edges

HelpModal._fit_keys ──▶ HelpModal.compose
legend_entries ──▶ HelpModal.compose
stage_cells ──▶ _stage_cells
line_row ──▶ stage_cells
board_rows ──▶ stage_cells
plan_widths ──▶ line_row
open_roadblocks ──▶ live_groups
live_groups ──▶ _roadblock_lines
open_roadblocks ──▶ stage_gantt
stage_gantt ──▶ _log_rows
stage_gantt ──▶ _roadblock_row
stage_gantt ──▶ _thread_lines
open_roadblocks ──▶ present_entry_tail
[Data: TaskboardApp.screen_stack] ──▶ HelpModal.compose
