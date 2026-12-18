# Code-Wire prototype — incP2 (plan_view.py, app.py, keymap.py, views.py) — the Plan view

Only the differences from `graph-baseline-P2.cw.md`, plus the new nodes the slice adds. TODAY
Friday 2026-12-18. Every value is read from `incP2/examples/examples.json` (the run of
2026-12-18 used the P1 mirror, `provenance.engine`; a value in parentheses is that run's, the
key wins). P1's engine (`taskboard/plan.py`) is consumed only through the entity
`[Outside: P1 plan.py]` (interfaces.md §P1→P2 + proposals IP-1, IP-4 of `e1-notes.md`).

Every renderer in `plan_view.py` returns a Rich `Text` built from pieces (`Text()`, `append`,
`Text.assemble`) — never a markup parser over a typed or stored string — so the markup census
(`tests/test_markup_census.py`) trusts each `-> Text` call with no new exemption (LLR-5846.3).
The field's ground and the ruler come from `views.gantt_field_text` / `gantt_ruler_texts`, whose
cells hold app glyphs only.

## Nodes

PlanView.__init__
req: LLR-5840.1, LLR-5847.2
in: str project_id; str board_path; str draft
out: None
func: NEW: holds the planned project's id, the open board's path (the draft's key) and the draft text to load; no reading yet
module: taskboard/plan_view.py
examples: (TC-6800) project_id `p-globex`, draft `""` → a Plan with an empty field

PlanView.compose
req: LLR-5841.1, LLR-5841.6
in: (none)
out: ComposeResult widgets
func: NEW: yields, top to bottom, `Static#pv-head` (5 rows), `Horizontal#pv-body` holding `PlanArea#pv-field` and `Static#pv-bars`, `Static#pv-foot`, then a bottom `Vertical` of `Ribbon(id="ribbon")`, `StatusLine(id="statusline")` and `Static#pv-keys`
module: taskboard/plan_view.py
examples: (TC-6805) at 196×62 → rows 1–5 head, `10` field rows (`layout.196x62.field_rows_9_lines`), the foot, then the ribbon, the status line and the key line as the last three rows

PlanView.on_mount
req: LLR-5840.1, LLR-5841.6, LLR-5844.2, LLR-5844.3, LLR-5847.2
in: (none)
out: None
func: NEW: reads ONCE the finished stages (`readable_boards` → P1 `finished_stages(boards, cal)`) and the solo slots (`solo_slots`); loads the draft, puts the cursor at its end, focuses the field; sets the ribbon's clocks from the board and a 1 s interval that updates it; `_reread` then `_paint`
module: taskboard/plan_view.py
modify: [Data: PlanReading] (replace)
examples: (TC-6845) draft `scenarios.typed.text` → field text equal, cursor (`draft_cursor.row`, `draft_cursor.column`) (`8`, `13`)
examples: (TC-6827) a registry of three boards → each other board read once here and never again until close

PlanView.on_resize
req: LLR-5841.2, LLR-5841.3
in: Resize event
out: None
func: NEW: re-applies the width tier and the field height (`plan_widths`, `field_height`), then `_paint`
module: taskboard/plan_view.py
examples: (TC-6806) 196×62 → 80×24 → field `24`, chip `7`, gantt `40`, end `6` (`layout.80x24`)

PlanView.on_text_area_changed
req: LLR-5842.7, LLR-5842.8
in: TextArea.Changed event
out: None
func: NEW: on every text change: `_reread`, the field height, `_paint` — all before the next key is handled
module: taskboard/plan_view.py
examples: (TC-6818) line 10 typed `S` → line 10's row chip `~10d` (`scenarios.live[0].chip`); after `Soporte inicial` → `~19d` (`scenarios.live[14].chip`)

PlanView.on_text_area_selection_changed
req: LLR-5843.3, LLR-5852.2
in: TextArea.SelectionChanged event
out: None
func: NEW: the cursor moved: `_paint` only (the cursor line's background and the read-back); no re-read
module: taskboard/plan_view.py
examples: (TC-6823) cursor to line 7 of `scenarios.late.text` → read-back `scenarios.late.readback`

PlanView._reread
req: LLR-5842.7, LLR-5844.2
in: (none)
out: PlanReading reading
func: NEW: P1 `read_plan(text, today)`, `size_of(step, finished, board_name)` per step, `schedule(steps, sizes, slots' dates, cal, today, deadline)`, and the line-kind map (stage, task, deadline, problem, plain); reads no file
module: taskboard/plan_view.py
modify: [Data: PlanReading] (replace)
examples: (TC-6818) text `scenarios.typed.text` → 7 rows; line 3 kind task of `Diseño`; header right `scenarios.typed.header_right`

PlanView._paint
req: LLR-5841.1, LLR-5841.4, LLR-5843.3
in: (none)
out: None
func: NEW: composes the frame from the reading at the screen's size: head (`header_text`, `legend_text`, `ruler_texts`, `project_row`), the bars (`line_row` for each field row from the field's `scroll_y`), the foot (`foot_rows` over the read-back, slots, PLAN, WHERE, BOARD, HOW sections), the key line (`keymap.key_line`)
module: taskboard/plan_view.py
examples: (TC-6808) `scroll.text` at 194×29, cursor on line 40 → bar row `r` holds `scroll.end_chips[scroll_y + r]`
examples: (TC-6805) every painted row's cell width `196` at 196×62

PlanView.action_size
req: LLR-5845.2, LLR-5845.3, LLR-5845.5
in: int n
out: None
func: NEW: on a stage line, replaces the line with `size_line(line, n)` (n = 0 drops the size); on any other line nothing; the edit goes through the field so the 20,000 cap and the re-read apply
module: taskboard/plan_view.py
examples: (TC-6834) `alt+5` on `Capacitación` → `Capacitación 5`; header right then `scenarios.sizekey.header_right`
examples: (TC-6837) `alt+5` on `  - Mockups` → text unchanged

PlanView.action_solo
req: LLR-5845.4, LLR-5845.5
in: (none)
out: None
func: NEW: on a stage line, replaces the line with `solo_line(line)`; on any other line nothing
module: taskboard/plan_view.py
examples: (TC-6836) `alt+s` on `| Integración con SAP` → `| ! Integración con SAP`

PlanView.action_keep
req: LLR-5848.1, LLR-5849.1, LLR-5849.2, LLR-5849.3
in: (none)
out: None
func: NEW: refuses with `copy.keep_problem`/`keep_problem_more` when the reading holds a problem, `copy.keep_empty` with no step, `copy.keep_too_many` past `constants.stages_max`; else P1 `plan_records(schedule, project_id)` and `TaskboardApp.keep_plan(project_id, stages, tasks, text)`
module: taskboard/plan_view.py
examples: (TC-6853) text `Diseño\nby banana` → `copy_examples.keep_problem`, nothing written
examples: (TC-6855) 33 stage lines → `copy_examples.keep_too_many_33`
examples: (TC-6847) `scenarios.deadline.text` → `keep_plan` called with 7 stages and 2 tasks

PlanView.action_close
req: LLR-5847.1
in: (none)
out: None
func: NEW: `esc`: stores the text in `plan_drafts[(board_path, project_id)]` and pops the Plan; the kanban as it was
module: taskboard/plan_view.py
modify: [Data: TaskboardApp.plan_drafts] (replace)
examples: (TC-6844) text `scenarios.typed.text`, `esc` → `plan_drafts[(<dev board path>, "p-globex")]` equals it; the board file's bytes unchanged

PlanArea._on_paste
req: LLR-5846.1, LLR-5846.2
in: Paste event
out: None
func: NEW: inserts `clean_paste(event.text)` at the cursor (through `edit`, so the cap applies) and stops the event
module: taskboard/plan_view.py
examples: (TC-6841) paste `paste.mixed.raw` → the field gains `paste.mixed.clean`
examples: (TC-6841) paste `paste.only_controls.raw` → nothing inserted

PlanArea.edit
req: LLR-5846.1
in: Edit edit
out: EditResult? result
func: NEW: refuses an edit whose result would exceed `constants.text_max` characters — the text unchanged, the notice `copy.text_cap` — else Textual's `TextArea.edit`
module: taskboard/plan_view.py
examples: (TC-6840) a `19999`-character text plus `x` → accepted; then `y` → refused, `copy_examples.text_cap`
examples: (TC-6840) a `25000`-character paste into an empty field → refused, the field empty

PlanArea.watch_scroll_y
req: LLR-5841.4
in: float value
out: None
func: NEW: the field scrolled: asks the Plan to repaint its bar rows from the new first visible line
module: taskboard/plan_view.py
examples: (TC-6808) cursor from line 40 to line 1 of `scroll.text` → row 1 holds `scroll.end_chips["1"]`

clean_paste
req: LLR-5846.2
in: str text
out: str cleaned
func: NEW: `\r\n` and `\r` to `\n`, then the shipped `models.strip_controls` (tab and newline kept)
module: taskboard/plan_view.py
examples: (TC-6841) `paste.mixed.raw` → `paste.mixed.clean`; `paste.tab_kept.raw` → `paste.tab_kept.clean`

size_line
req: LLR-5845.2, LLR-5845.3
in: str line; int n
out: str line
func: NEW: drops a trailing word of digits with an optional `d`/`w` (ASCII), then appends ` <n>` when n ≥ 1; keeps the line's indentation and marks
module: taskboard/plan_view.py
examples: (TC-6834) (`keys_on_line.alt3_replaces_3w`) `Desarrollo 3w`, n `3` → `Desarrollo 3`
examples: (TC-6835) (`keys_on_line.alt0_drops_size`) `Lanzamiento 2`, n `0` → `Lanzamiento`; `Diseño`, n `0` → `Diseño`

solo_line
req: LLR-5845.4
in: str line
out: str line
func: NEW: toggles `! ` before the step's name, after the indentation and a leading `| `
module: taskboard/plan_view.py
examples: (TC-6836) `Capacitación` → `! Capacitación`; `! QA` → `QA`; `  Diseño` → `  ! Diseño` (`keys_on_line`)

plan_widths
req: LLR-5841.2
in: int width
out: PlanWidths widths
func: NEW: the width tiers: field 34/30/24, chip 10/9/7, end 7/7/6, gantt the rest after three gutters (at least 10)
module: taskboard/plan_view.py
examples: (TC-6806) width `196` → field `34`, chip `10`, gantt `142`, end `7`; width `80` → `24`, `7`, `40`, `6` (`layout`)

field_height
req: LLR-5841.3
in: int lines; int height
out: int rows
func: NEW: `max(8, min(lines + 1, height − 10))`
module: taskboard/plan_view.py
examples: (TC-6807) lines `40`, height `29` → `19`; lines `40`, height `24` → `14`; lines `0`, height `62` → `8` (`layout.*.field_rows_*`)

plan_axis
req: LLR-5841.5, LLR-5846.4
in: PlanReading reading; int field_w; date today; list slots
out: GanttAxis ax
func: NEW: the days TODAY, every row's start and end, the deadline, and each solo slot that starts before the finish + 21 days, clamped to the calendar's limits less 8 days (as `_stage_axis`); one day before and two after; `views.gantt_axis`; the empty text: TODAY to TODAY + 60 days
module: taskboard/plan_view.py
examples: (TC-6809) `scenarios.typed` at field `142` → start `2026-12-17`, k `1` (`axis.196x62`)
examples: (TC-6843) deadline `9999-12-30` → an axis whose last day is at most `9999-12-23`, no `OverflowError`

header_text
req: LLR-5843.1, LLR-5843.2
in: Project project; int n_tasks; tuple? chip; PlanReading reading; int width
out: Text row
func: NEW: the board chip (`views.board_chip_text`), `◆ PLAN · ` bold bright, the project's name bold in its hue, ` · <N> task(s), no stages`; right: `plan finish …`, `start by … · deadline …` or `▲ <k> wd past the deadline` (over, bold), then ` · <E> of <S> sizes ~`; the right part dropped when it does not fit
module: taskboard/plan_view.py
examples: (TC-6821) → left `scenarios.typed.header_left` (`◆ PLAN · Portal Globex · 3 tasks, no stages`)
examples: (TC-6822) → right `scenarios.deadline.header_right`, `scenarios.late.header_right`, `scenarios.typed.header_right`

legend_text
req: LLR-5841.1, LLR-5852.2
in: int width
out: Text row
func: NEW: `copy.legend_left` and, right-aligned, `copy.legend_full`, else `copy.legend_short`, else nothing, by what fits
module: taskboard/plan_view.py
examples: (TC-6805) width `196` → ends with `▼ deadline`; width `80` → ends with `┄ waits  ▼`

ruler_texts
req: LLR-5841.5
in: GanttAxis ax; date today; date? deadline; bool? fits; PlanWidths widths
out: list[Text] rows
func: NEW: the month row with `ruler_label` right-aligned in the label column and `▼` (bright when it fits, over when not) at the deadline's cell, and the day row — both from `views.gantt_ruler_texts`
module: taskboard/plan_view.py
examples: (TC-6809) label `ruler_label` (`today Fri Dec 18`); `scenarios.deadline` → `▼` at the cell of `2027-03-26`

project_row
req: LLR-5842.6
in: Project project; PlanReading reading; GanttAxis ax; PlanWidths widths; date today
out: Text row
func: NEW: `▾ <project>` in its hue, chip `<wd>wd`, `●` at the plan's start, `─` through, `┤` at its finish (the hue), end chip `<Mon D>` bright; with no step the label and the blank ground only
module: taskboard/plan_view.py
examples: (TC-6817) `scenarios.typed` → chip `scenarios.typed.project_row.chip` (`57wd`), end chip `Mar 9`

line_row
req: LLR-5842.1, LLR-5842.2, LLR-5842.3, LLR-5842.4, LLR-5842.5, LLR-5844.7
in: int line_no; PlanReading reading; GanttAxis ax; str hue; PlanWidths widths; date today; bool cursor
out: Text row
func: NEW: one bar row by the line's kind — stage: chip, `views.stage_cells` with fill `━`/`╍`, the `┄` wait run, the `┊` guide, end chip; task: `task`, `╶─╴` on its stage's cells; deadline: `deadline`, `▼`, end chip; problem: `? <message>` cut; plain: the ground; past the text: blank; the empty text's row 1: `copy.hint`; on `cursor_line_bg` when `cursor`
module: taskboard/plan_view.py
examples: (TC-6812) line 1 of `scenarios.typed` → chip `~9d`, `╍` from cell `4` to `14` (`axis.196x62.rows.Descubrimiento`), end chip `Dec 31`
examples: (TC-6813) line 7 → chip `~5d !`, `┄` from the cell of `2027-02-08` to the cell before `2027-02-15`
examples: (TC-6815) line 10 of `scenarios.deadline` → chip `deadline`, `▼`, end chip `Mar 26`

readback_text
req: LLR-5843.3
in: int line_no; PlanReading reading; str board_name; int width
out: Text row
func: NEW: `▸ ` (accent) and the cursor line's words by kind (stage, task, deadline, problem, plain), every name a literal piece, cut with `…` to the width
module: taskboard/plan_view.py
examples: (TC-6823) line 2 of `scenarios.typed` → `scenarios.typed.readback`; line 7 of `scenarios.late` → `scenarios.late.readback`

verdict_rows
req: LLR-5843.4
in: PlanReading reading; int width
out: list[Text] rows
func: NEW: the PLAN rule `copy.rule_plan` and the two verdict rows for no deadline / fits / short (P1's `fits`, `latest_start`, `short`)
module: taskboard/plan_view.py
examples: (TC-6824) `scenarios.late` → `scenarios.late.verdict`; `scenarios.deadline` → `scenarios.deadline.verdict`

wait_rows
req: LLR-5843.5
in: PlanReading reading; list slots; int width
out: list[Text] rows
func: NEW: one `┄ <stage> waits <w> wd: <label> is solo too (<Mon D> instead of <Mon D>)` per waiting row; `<label>` the slot or plan solo stage the would-be dates overlap
module: taskboard/plan_view.py
examples: (TC-6825) `scenarios.typed` → `scenarios.typed.waits`

where_rows
req: LLR-5844.1, LLR-5844.3
in: PlanReading reading; str board_name; int unreadable; int width
out: list[Text] rows
func: NEW: the WHERE rule and one row per estimated step (name cut to 22, `~<n>d`, the source by rung, the detail dropped when it does not fit), then `copy.unreadable_one`/`unreadable_many` when `unreadable` ≥ 1; nothing without an estimated step
module: taskboard/plan_view.py
examples: (TC-6826) `scenarios.typed` → `scenarios.typed.where` (5 rows)
examples: (TC-6828) unreadable `2` → last row `copy_examples.unreadable_two`

slot_rows
req: LLR-5844.4
in: list slots; GanttAxis ax; PlanWidths widths; date today
out: list[Text] rows
func: NEW: one row per solo slot: `! <project> · <stage>` (`!` in hd), the slot's bar through `views.stage_cells`, end chip
module: taskboard/plan_view.py
examples: (TC-6829) `scenarios.typed.busy_rows` → `! App móvil · QA`, end chip `Feb 12`

board_rows
req: LLR-5844.5
in: Board board; str project_id; GanttAxis ax; PlanWidths widths; date today
out: list[Text] rows
func: NEW: the BOARD rule and one row per other unarchived project with a stage not done: `▾ <project>` in its hue, every stage through `views.stage_cells` (`reached` when done), `!` at a solo stage's start, end chip of the latest end
module: taskboard/plan_view.py
examples: (TC-6830) Desarrollo → `scenarios.typed.board_rows` (`▾ Portal Acme` `Jan 15`, `▾ App móvil` `Feb 26`), rule `scenarios.typed.rule_board`

cue_rows
req: LLR-5844.7
in: int width
out: list[Text] rows
func: NEW: the HOW TO WRITE IT rule and the six `copy.cues` rows (the typed form bright, cut to 18; the words mut)
module: taskboard/plan_view.py
examples: (TC-6832) width `196` → 7 rows, the second `  Diseño              a stage; with no size it takes one from your finished stages (~)`

rule_text
req: LLR-5843.4, LLR-5844.1, LLR-5844.5, LLR-5846.3
in: list[tuple(str, str)] title; int width
out: Text row
func: NEW: `── ` + the title pieces (bold bright head, mut tail, a board name a literal piece) + ` ` + `─` to the width
module: taskboard/plan_view.py
examples: (TC-6842) title `THE BOARD IN THOSE WEEKS` + ` · [b]Dev[/b]'s other projects` → the plain text holds `[b]Dev[/b]` as typed

foot_rows
req: LLR-5844.6
in: list sections; int rows; int width
out: list[Text] rows
func: NEW: the sections in order (read-back, slots, a blank row, PLAN, WHERE, BOARD, HOW); when they exceed `rows`, the first `rows − 1` and `copy.overflow` counting the rest
module: taskboard/plan_view.py
examples: (TC-6831) `scenarios.typed` at 194×29 → `11` rows (`layout.194x29.foot_rows_9_lines`), the last `… <N> more rows: a taller window shows every source; the cursor line's is above`

readable_boards
req: LLR-5844.2, LLR-5844.3
in: TaskboardApp app
out: tuple(list boards, int unreadable) boards
func: NEW: `(name, board)` of the open board as held and of every other active board `app.board_lanes` reads, and the count of lanes whose board is `None`
module: taskboard/plan_view.py
examples: (TC-6828) a registry with one board raising `PermissionError` → two boards, unreadable `1`

solo_slots
req: LLR-5844.4, LLR-5843.5
in: Board board; str project_id; date today
out: list[tuple(date, date, str)] slots
func: NEW: the open board's other unarchived projects' stages with `Stage.solo`, not done, both dates read, end on or after today, as `(start, end, "<project> · <stage>")`
module: taskboard/plan_view.py
examples: (TC-6829) Desarrollo, `p-globex` → `[(2027-02-08, 2027-02-12, "App móvil · QA")]`

TaskboardApp.action_plan
req: LLR-5840.1, LLR-5840.2, LLR-5840.3, LLR-5840.4, LLR-5840.5, LLR-5847.2
in: (none)
out: None
func: NEW (`p`): `_board_wide_refusal("Plan")`; not the kanban → `copy.refuse_not_kanban`; the project — the focused one, else the selected card's — absent → `copy.refuse_no_project`; with a stage → `copy.refuse_has_stages`; else push `PlanView(project_id, board path, plan_drafts.get(key, ""))`
module: taskboard/app.py
examples: (TC-6800) kanban, `Accesos a SAP` selected → `PlanView` for `p-globex` on top
examples: (TC-6803) `Pruebas de carga` selected → `copy_examples.refuse_has_stages`

TaskboardApp.check_action
req: LLR-5845.6
in: str action; tuple parameters
out: bool? allowed
func: CHANGED: `PlanView` joins the screens that hold the seat: while it is on the stack only `quit` of the seat acts
module: taskboard/app.py
examples: (TC-6838) the Plan on the stack, action `cursor` → `False`; action `kanban_sort` → `False`; action `quit` → `True`

TaskboardApp.keep_plan
req: LLR-5848.1, LLR-5848.2, LLR-5848.3, LLR-5848.4, LLR-5848.5, LLR-5848.6, LLR-5849.4, LLR-5850.1, LLR-5847.1
in: str project_id; list stages; list tasks; str text
out: bool kept
func: NEW: appends the stages (normalised) and the tasks (first phase, one `stamp()` for those without `created`), one `save_atomic` of the board as held (the last save wins); on `OSError` removes them, warns `copy.save_failed`, returns False; else pushes `{"plan": {project_id, stage_ids, task_ids}}`, keeps `text` as the draft, pops the Plan, `action_view("gantt")`, focuses the project, `stage_sel = None`, `_outcome(copy.outcome, undo=True, title="Plan")`
module: taskboard/app.py
modify: [Data: TaskboardApp._undo_stack] (append); [Data: TaskboardApp.plan_drafts] (replace)
examples: (TC-6850) `scenarios.deadline` → status line `scenarios.deadline.outcome` + ` · u undo`
examples: (TC-6849) → `save_atomic` `1` call, `save` `0`, `history.append` `0`
examples: (TC-6856) `save_atomic` raising `PermissionError(13, "Permission denied")` → `copy_examples.save_failed`, stages `[]`, the undo stack unchanged, the Plan on top

TaskboardApp.action_undo
req: LLR-5850.2, LLR-5850.3, LLR-5850.4
in: (none)
out: None
func: CHANGED: a `plan` entry: the project missing → skipped, no write; else remove its stages with the entry's ids and the board's tasks with its ids still present, one `save` (the shipped `fail_save` on error), `say_outcome(copy.undo, undo=False)` with the counts removed
module: taskboard/app.py
modify: [Data: TaskboardApp._undo_stack] (replace)
examples: (TC-6866) after keeping `scenarios.deadline` → `scenarios.deadline.undo`
examples: (TC-6858) after a form edit adding `Extra` → the project's stages `Extra` alone

_stage_cells
req: LLR-5842.1, LLR-5842.9
in: GanttAxis ax; object stage; str tone; date? today = None; str? state = None; str fill = "━"
out: list[tuple(str, str)] cells
func: CHANGED: the cells between `┣` and `┫` take `fill` (default `━`, every shipped caller unchanged)
module: taskboard/views.py
examples: (TC-6820) the stage gantt of Portal Acme at 196×62 → byte-identical to the base
examples: (TC-6812) fill `╍` for `Diseño` on `axis.196x62` → `┣╍╍╍╍╍╍╍╍╍╍╍╍╍┫` on cells `15`–`29`

stage_cells
req: LLR-5842.1, LLR-5844.4, LLR-5844.5
in: GanttAxis ax; date start; date end; str tone; date today; str fill = "━"
out: list[tuple(str, str)] cells
func: NEW: the public name of the one bar drawing for two dates: a `Stage` stub over `_stage_cells`
module: taskboard/views.py
examples: (TC-6829) `2027-02-08`→`2027-02-12`, tone `sky` on `axis.196x62` → `┣━━━┫`

gantt_field_text
req: LLR-5842.1, LLR-5846.3
in: list[tuple(str, str)] cells; GanttAxis ax; frozenset guides; frozenset weekends
out: Text field
func: NEW: the shipped ground (`_gantt_field`) as a Rich `Text` for a Textual screen; the cells hold app glyphs only
module: taskboard/views.py
examples: (TC-6812) the `Diseño` cells → a `Text` of cell width `142` whose plain text equals the markup's plain text

gantt_ruler_texts
req: LLR-5841.5
in: GanttAxis ax; date today; dict marks
out: tuple(Text month, Text day) rows
func: NEW: the shipped month and day rows (`gantt_month_row`, `gantt_day_row` with the weekend shade) as Rich `Text`
module: taskboard/views.py
examples: (TC-6809) `axis.196x62`, marks `{}` → two `Text` of cell width `142`

## Entities

[Data: PlanReading]
in: dataclass
desc: NEW: the Plan's reading of its text: `text`, `plan` (P1 `PlanText`), `sizes`, `schedule`, `kinds` (line number → stage / task / deadline / problem), `finished` and `slots` (read once on mount); replaced on every text change

[Data: TaskboardApp.plan_drafts]
in: dict[tuple[str, str], str]
desc: NEW: the session's drafts keyed by (board file path, project id); written by `esc` and by an accepted keep; never written to a file

[Data: TaskboardApp._undo_stack]
in: list[dict]
desc: CHANGED: gains the shape `{"plan": {"project_id", "stage_ids", "task_ids"}}`, one per accepted keep

[Interface: KEYMAP seat]
desc: CHANGED: `Key("p", "p", "plan", "Plan", group="misc", bar=False)` and `Key("Q", "Q", "add_project", "New proj", group="misc", bar=False)` right after it
offers: (TC-6800) "p Plan" → TaskboardApp.action_plan
offers: (TC-6860) "Q New proj" → TaskboardApp.action_add_project

[Interface: Plan key line]
desc: NEW: `PlanView`'s priority bindings and the key line `key_line.pairs`; `↵` is the field's own newline
offers: (TC-6847) "ctrl+s Keep" → PlanView.action_keep
offers: (TC-6844) "esc Close · the draft waits" → PlanView.action_close
offers: (TC-6834) "alt+1…6 Size" → PlanView.action_size
offers: (TC-6835) "alt+0 Size from history ~" → PlanView.action_size
offers: (TC-6836) "alt+s Solo" → PlanView.action_solo

[Outside: P1 plan.py]
desc: owned by P1 (interfaces.md §P1→P2): `read_plan(text, today) -> PlanText` (+ IP-1 `Step.task_lines`, `PlanText.deadline_line`), `finished_stages(boards, cal)`, `size_of(step, finished, board_name) -> Size`, `schedule(steps, sizes, busy_solo, cal, today, deadline) -> Schedule`, `plan_records(schedule, project_id)` (+ IP-4 the stored stage dicts, the first phase)

[Outside: P0 tray and status line]
desc: owned by P0: what the Plan's `Ribbon` and `StatusLine` show beyond the clock (the toast, the counter) — seam IP-6

[I/O: board file]
desc: the open board's JSON; one `save_atomic` per accepted keep, one `save` per undone keep; nothing while the Plan is open otherwise

## Edges

[Interface: KEYMAP seat] ──▶ TaskboardApp.action_plan
TaskboardApp.action_plan ──▶ TaskboardApp._board_wide_refusal
[Data: TaskboardApp.plan_drafts] ──▶ TaskboardApp.action_plan
TaskboardApp.action_plan ──▶ PlanView.__init__
PlanView.on_mount ──▶ readable_boards
PlanView.on_mount ──▶ solo_slots
readable_boards ──▶ board_lanes
[Outside: P1 plan.py] ──▶ PlanView.on_mount
[Outside: P1 plan.py] ──▶ PlanView._reread
PlanView.on_text_area_changed ──▶ PlanView._reread
PlanView._reread ──▶ [Data: PlanReading]
[Data: PlanReading] ──▶ PlanView._paint
PlanView.on_text_area_selection_changed ──▶ PlanView._paint
PlanArea.watch_scroll_y ──▶ PlanView._paint
PlanView._paint ──▶ plan_axis
PlanView._paint ──▶ header_text
PlanView._paint ──▶ legend_text
PlanView._paint ──▶ ruler_texts
PlanView._paint ──▶ project_row
PlanView._paint ──▶ line_row
PlanView._paint ──▶ readback_text
PlanView._paint ──▶ verdict_rows
PlanView._paint ──▶ wait_rows
PlanView._paint ──▶ where_rows
PlanView._paint ──▶ slot_rows
PlanView._paint ──▶ board_rows
PlanView._paint ──▶ cue_rows
PlanView._paint ──▶ foot_rows
PlanView._paint ──▶ key_line
plan_axis ──▶ gantt_axis
ruler_texts ──▶ gantt_ruler_texts
gantt_ruler_texts ──▶ gantt_month_row
gantt_ruler_texts ──▶ gantt_day_row
line_row ──▶ stage_cells
slot_rows ──▶ stage_cells
board_rows ──▶ stage_cells
stage_cells ──▶ _stage_cells
line_row ──▶ gantt_field_text
gantt_field_text ──▶ _gantt_field
header_text ──▶ board_chip_text
verdict_rows ──▶ rule_text
where_rows ──▶ rule_text
board_rows ──▶ rule_text
cue_rows ──▶ rule_text
readback_text ──▶ fit
PlanArea._on_paste ──▶ clean_paste
PlanView.action_size ──▶ size_line
PlanView.action_solo ──▶ solo_line
[Interface: Plan key line] ──▶ PlanView.action_keep
PlanView.action_keep ──▶ TaskboardApp.keep_plan
TaskboardApp.keep_plan ──▶ [I/O: board file]
TaskboardApp.keep_plan ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp.keep_plan ──▶ [Data: TaskboardApp.plan_drafts]
TaskboardApp.keep_plan ──▶ TaskboardApp.action_view
TaskboardApp.keep_plan ──▶ TaskboardApp._outcome
PlanView.action_close ──▶ [Data: TaskboardApp.plan_drafts]
[Data: TaskboardApp._undo_stack] ──▶ TaskboardApp.action_undo
TaskboardApp.action_undo ──▶ [I/O: board file]
TaskboardApp.action_undo ──▶ TaskboardApp.say_outcome
[Outside: P0 tray and status line] ──▶ PlanView.compose
