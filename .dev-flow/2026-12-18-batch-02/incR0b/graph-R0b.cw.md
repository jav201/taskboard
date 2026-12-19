# Code-Wire prototype — incR0b (views.py, plan_view.py, modals.py, tray.py) — 80×24 and a roadblock's silence in working days

Only the differences from `graph-baseline-R0b.cw.md`, plus the new nodes the slice adds. Split
from `incR0/graph-R0.cw.md` at E3 (R-E3-B9-1); the E3 rulings are visible in `_stage_cells` /
`stage_cells` / `board_rows` (the form only where one stage owns the row: E3-R0-7, R-E3-B9-4),
`line_row` (the task's `╶╴`: E3-R0-8), `HelpModal._fit_keys` (the fixed Legend lines: E3-R0-17),
and the new `silent_wd` with its callers in `tray.py` and `views.py` (R-OWN-9-2, R-E3-B9-3,
E3-R0-2/3/4). TODAY Friday 2026-12-18 (the stage gantt cases on Monday 2026-12-21,
`stage.today`). Every value is read from `incR0b/examples/examples.json` (the mirror of R0b's rules
in `compute_examples.py`, patched into the shipped drawing).

Unchanged and kept for the reader: `legend_entries`, `open_roadblocks` (who is silent),
`[Interface: models._workdays_between]`, `[Data: Board.settings.calendar]`.

## Nodes

HelpModal.compose
req: LLR-5909.1, LLR-5909.2, LLR-5909.3, LLR-5909.4, LLR-5909.5, LLR-5909.6
in: (none)
out: ComposeResult
func: CHANGED: the Legend and Example group and the Usage column are composed so they can stand side by side (Usage left, 48 cells) or stacked (Legend, Example, Usage, each at the content width W = box width − 7, then the Keys band); the meaning `Label` takes its column's width and wraps at spaces; Legend lines stay `_HelpLine` (LLR-1104.1's clip)
module: taskboard/modals.py
examples: (TC-7040) kanban at 80×24 → stacked; the Legend lines `help.kanban@80x24.r0b.legend` whole
examples: (TC-7041) kanban at 196×62 → side by side; the meaning in 2 rows `help.kanban@196x62.r0b.meaning_rows`

HelpModal._fit_keys
req: LLR-5909.1, LLR-5909.6
in: (none)
out: None
func: CHANGED: on mount and resize also decides the layout: stacked while `W − 48` is less than the widest FIXED Legend line (every line but a milestone class's `<name> · a milestone class`) or the Example line (cells), side by side otherwise; then lays out the Keys band and the Global line at W as shipped
module: taskboard/modals.py
examples: (TC-7038) `help.*.r0b.stacked`: 80×24 kanban, gantt, lanes, chains → stacked (right 21); 196×62 kanban and gantt, 194×29 kanban, 118×30 gantt → side by side (right 55–56)
examples: (TC-7038) `help_class_case`: the gantt at 118×30, a 70-cell class line, right 55, widest fixed 54 → side by side; the class line clips
examples: (TC-7043) the kanban at 194×29 → the shipped frame outside the meaning rows, `pinned_foot_rows` masked

legend_entries
req: LLR-5909.1
in: str mode; Board board; date? today
out: list[tuple[str, str]]
func: unchanged; its milestone class lines are the ones `_fit_keys` leaves out of the decision
module: taskboard/views.py
examples: (TC-7038) `help.gantt@118x30.widest_fixed_legend` 54

_stage_cells
req: LLR-5907.1, LLR-5907.2, LLR-5907.3, LLR-5907.4, LLR-5907.5, LLR-5907.6
in: GanttAxis ax; stage; str tone; date? today; str? state; str fill = "━"; bool form = True
out: list[tuple[str, str]]
func: CHANGED: with `form` on, a plan span whose start and end fall in one cell `a` inside a field of at least 2 cells draws `┣┫` at `a, a+1` (at `a−1, a` when `a` is the last cell), in the tone; an overrun runs from the cell after the form's `┫` through the closed day (`┅`, `┫` in `soon`), or turns the form's `┫` `soon` when the closed day's cell is not past it; the today column is blanked only when `a < tc ≤` the stage's own end (or overrun) cell; every other span, a one-cell field, and any span with `form` off as shipped
module: taskboard/views.py
examples: (TC-7031) `bar_units.mid` → `........┣┫..........`; the Plan's `Lanzamiento 2` at 80×24 → `plan_80x24.typed.lanzamiento_after`
examples: (TC-7032) `bar_units.last_cell` → `..................┣┫`
examples: (TC-7033) `bar_units.overrun_far` → `........┣┫┅┅┫.......`; `overrun_next` → `┣┫` with the `┫` in `soon`
examples: (TC-7034) `bar_units.today_next_cell` → `.........┣┫.........`
examples: (TC-7035) `bar_units.sweep` → 3,891 spans not one cell, 0 differ from shipped
examples: (TC-7074) `bar_units.mid.r0b_form_off` → `........┫...........` (shipped)

stage_cells
req: LLR-5907.1, LLR-5907.6
in: GanttAxis ax; date start; date end; str tone; date today; str fill = "━"; date? closed = None; bool form = True
out: list[tuple[str, str]]
func: CHANGED: hands `form` to `_stage_cells`; the Plan's stage rows and solo slots keep the default (each stage owns its row)
module: taskboard/views.py
examples: (TC-7031) the Plan at 80×24, `Lanzamiento 2` → `plan_80x24.typed.lanzamiento_after` (`┣┫`)

board_rows
req: LLR-5907.6
in: Board board; str project_id; GanttAxis ax; PlanWidths widths; date today; int width
out: list[Text]
func: CHANGED: every stage through `stage_cells(…, form=False)`: the composed row as shipped
module: taskboard/plan_view.py
examples: (TC-7074) `board_rows.*.r0b` equal to `.shipped`; the E1 rule would give `board_rows.one_cell_then_next.e1_form_everywhere` (a lone `┣`)

plan_widths
req: LLR-5908.1
in: int width
out: PlanWidths
func: CHANGED: under 100 columns the chip is 8 cells and the gantt field one cell less; from 100 as shipped
module: taskboard/plan_view.py
examples: (TC-7036) `plan_80x24.widths_tiers`: 80 → `[24, 8, 6, 39]`, 99 → `[24, 8, 6, 58]`, 100 → `[30, 9, 7, 51]`

line_row
req: LLR-5907.7, LLR-5908.2
in: int line_no; PlanReading reading; GanttAxis ax; str hue; PlanWidths widths; date today; bool cursor
out: Text
func: CHANGED (the task branch): a task whose span falls in one cell inside a field of at least 2 cells draws `╶╴` on the two cells its stage's form takes (`a, a+1`, or `a−1, a` at the last cell); with the 8-cell chip the deadline row reads `deadline` whole
module: taskboard/plan_view.py
examples: (TC-7075) `bar_units.task_units.mid` → `........╶╴..........`; the Plan at 80×24 → `plan_80x24.task.task_after` under `plan_80x24.task.stage_after`
examples: (TC-7037) at 80×24 → `plan_80x24.deadline.deadline_row_after`

silent_wd
req: LLR-5960.1, LLR-5960.5, LLR-5961.6
in: str next_iso; date today; Calendar cal
out: int
func: NEW: the working days strictly after `next` and not after TODAY on `cal`, by `models._workdays_between` (weekdays minus the calendar's holidays, no per-day walk); called only for a roadblock without follow-up (LLR-5712.2), so `next` reads and is before TODAY
module: taskboard/views.py
examples: (TC-7060) `wd.mon_to_fri` 9 (11 calendar days), `wd.fri_to_sat` 0, `wd.board_holiday` 8, `wd.default_mx_us` 4
examples: (TC-7064) `wd.far_past` `0001-01-02` → 528,517 in `arithmetic_best_of_3_s` (1.3e-05 s)

open_roadblocks
req: LLR-5960.6
in: Project project; date today
out: tuple[Roadblock, ...]
func: unchanged: who is silent, and the calendar `silent_days` the order still sorts by
module: taskboard/entries.py
examples: (TC-7065) `tray.g1_count_r0b` = `tray.g1_count_shipped` (3); the Saturday roadblock stays in G1 with 0 working days

live_groups
req: LLR-5960.1, LLR-5960.4, LLR-5960.6, LLR-5960.7, LLR-5960.8
in: list lanes; date today
out: LiveGroups
func: CHANGED: per lane, `cal = models.board_calendar(<the lane's board>)` once (lenient: a setting that does not read gives the default); each G1 `LiveRow` gains `silent_wd = silent_wd(rb.next, today, cal)`; membership as shipped; the open board's lane is recounted when `_held_stamp` changes (`board.writes` after a Setup save)
module: taskboard/tray.py
modify: [Data: Board.settings.calendar] (read)
examples: (TC-7063) `tray.other_board`: `Operación`'s holiday 2026-12-15 → `Falta acceso VPN…` 3; on the open board's calendar it would read 4
examples: (TC-7066) `wd.bad_setting` → 4, the default calendar's count

_roadblock_lines
req: LLR-5960.2, LLR-5960.3
in: LiveRow x; str kind; int w; bool on
out: list[PanelLine]
func: CHANGED: G1's right end `f"{x.silent_wd}wd silent"`, the whole of it and `▲` in `over`; G2 and the second and detail lines as shipped
module: taskboard/tray.py
examples: (TC-7061) `tray.panel_r0b` → `▲ El proveedor no entrega la API de pagos  3wd silent`; `tray.saturday.row` → `0wd silent`

stage_gantt
req: LLR-5961.6
in: Board board; StageScope scope; sel; date? today; int width; int height
out: tuple[Text, dict]
func: CHANGED: builds `cal = models.board_calendar(board)` once per frame and hands it to `_log_rows`, `_roadblock_rows` and `_thread_lines`; in the lens `board` is the `LensBoard`, whose settings are the open board's (A-R0b-3)
module: taskboard/views.py
modify: [Data: Board.settings.calendar] (read)
examples: (TC-7073) the silent roadblock → `stage.r0b_wd` 4 in every seat (`stage.calendar_days` 6); `stage.order` as shipped

_log_rows
req: LLR-5961.1
in: projs; GanttAxis ax; geo; int label_w; int chip_w; int w; sel; date today; Calendar cal
out: list[str]
func: CHANGED: the silent lane's chip `f"{silent_wd(rb.next, today, cal)}wd"` in `over` bold
module: taskboard/views.py
examples: (TC-7068) `stage.silent_rows_after.196x59` → the lane ends `4wd`

_roadblock_row
req: LLR-5961.2, LLR-5961.3
in: _StageProj sp; Roadblock rb; int width; int owner_w; bool selected; date today; people; Calendar cal
out: str
func: CHANGED: the silent follow-up cell ` NO FOLLOW-UP · <N>wd `; below 100 columns the cell is 21 cells (was 19) and the title gives the 2 cells; the open age as shipped
module: taskboard/views.py
examples: (TC-7069) `stage.no_follow_up_after.196x59` → `NO FOLLOW-UP · 4wd  was Dec 15`
examples: (TC-7070) `stage.narrow_cell.12.r0b_cell_21` → ` NO FOLLOW-UP · 12wd `; `stage.narrow_title_cells.owner_8` 22 → 20

_thread_lines
req: LLR-5961.4
in: projs; sel; int width; int height; date today; people; Calendar cal
out: list[str]
func: CHANGED: while silent `◇ follow-up was due · nothing written since · <N>wd`
module: taskboard/views.py
examples: (TC-7071) `stage.thread_after.196x59` → `… nothing written since · 4wd`

present_entry_tail
req: LLR-5961.5
in: Project project; Entry entry; date today; ctx = None
out: str
func: CHANGED: `_entry_ctx(project, today, cal)` also holds the calendar of the board its caller draws (`present_entries…` pass `models.board_calendar(board)`; a caller with no board gets the default calendar); the silent tail ` · NO FOLLOW-UP · <N>wd`; `present_entry_row`'s token the same, reverse `over` only when whole
module: taskboard/views.py
examples: (TC-7072) `stage.log_block_after.196`, `stage.deck_after` → `… · NO FOLLOW-UP · 4wd`

## Entities

[Data: Board.settings.calendar]
in: dict?
desc: unchanged; now read through `models.board_calendar` by `live_groups` (per lane) and `stage_gantt` / the LOG blocks (the board drawn) for a roadblock's days

[Interface: models._workdays_between]
desc: unchanged; the one seat `silent_wd` counts through
offers: (TC-7064) "0001-01-02 → 2026-12-18 in 1.3e-05 s" → silent_wd

[Data: TaskboardApp.screen_stack]
in: list[Screen]
desc: as in the baseline

## Edges

HelpModal._fit_keys ──▶ HelpModal.compose
legend_entries ──▶ HelpModal._fit_keys
stage_cells ──▶ _stage_cells
line_row ──▶ stage_cells
board_rows ──▶ stage_cells
plan_widths ──▶ line_row
[Interface: models._workdays_between] ──▶ silent_wd
[Data: Board.settings.calendar] ──▶ live_groups
[Data: Board.settings.calendar] ──▶ stage_gantt
open_roadblocks ──▶ live_groups
silent_wd ──▶ live_groups
live_groups ──▶ _roadblock_lines
open_roadblocks ──▶ stage_gantt
stage_gantt ──▶ _log_rows
stage_gantt ──▶ _roadblock_row
stage_gantt ──▶ _thread_lines
silent_wd ──▶ _log_rows
silent_wd ──▶ _roadblock_row
silent_wd ──▶ _thread_lines
silent_wd ──▶ present_entry_tail
open_roadblocks ──▶ present_entry_tail
[Data: TaskboardApp.screen_stack] ──▶ HelpModal.compose
