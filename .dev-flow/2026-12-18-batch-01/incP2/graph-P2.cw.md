# Code-Wire prototype — incP2 (plan_view.py, app.py, keymap.py, views.py) — the Plan view

Only the differences from `graph-baseline-P2.cw.md`, plus the new nodes the slice adds. TODAY
Friday 2026-12-18. Every value is read from `incP2/examples/examples.json` (the E3 run executes
P1's own mirror, `provenance.engine`, on P1's round fixture; a value in parentheses is that
run's, the key wins). P1's engine (`taskboard/plan.py`) is consumed only through the entity
`[Outside: P1 plan.py]` (interfaces.md §P1→P2 as amended: I-P1-3, I-P1-7, I-P1-8).

E3 split (R-E3-B8-1): `ctrl+s` keep, the undo, the quit question and `Q` are P3's
(`incP3/graph-P3.cw.md`); the `ctrl+s` binding stays on `PlanView` and calls P3's hook
`[Outside: P3 keep]`. E3 also withdrew `size_line`, `solo_line` (P1's helpers, R-E3-B8-5),
`solo_slots` (P1's `busy_solo`) and the Plan's own clock interval (E3-P2-13).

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
func: NEW: yields, top to bottom, `Static#pv-head` (5 rows), `Horizontal#pv-body` holding `PlanArea#pv-field` and `Static#pv-bars`, `Static#pv-foot`, then a bottom `Vertical` of `Ribbon(id="ribbon")`, P0's `StatusRow` (`#statusline` + `#counter`, I-P0-3: no `y` part off the main screen) and `Static#pv-keys`
module: taskboard/plan_view.py
examples: (TC-6805) at 196×62 → rows 1–5 head, `10` field rows (`layout.196x62.field_rows_9_lines`), the foot, then the ribbon, the status line and the key line as the last three rows

PlanView.on_mount
req: LLR-5840.1, LLR-5841.6, LLR-5844.2, LLR-5844.3, LLR-5844.8, LLR-5847.2
in: (none)
out: None
func: NEW: builds ONCE the index (`readable_boards` → P1 `finished_stages(quads)`) and the solo slots (P1 `busy_solo(board as held, project_id, today)`); loads the draft, puts the cursor at its end, focuses the field; sets the ribbon's clocks from the board (the shared `_tick` updates it; no interval here); `_preview`
module: taskboard/plan_view.py
modify: [Data: PlanReading] (replace)
examples: (TC-6845) draft `scenarios.typed.text` → field text equal, cursor (`draft_cursor.row`, `draft_cursor.column`) (`8`, `13`)
examples: (TC-6827) the fixture's registry → each other board's file read once here, through `read_board_quiet`, and never again until close
examples: (TC-6871) the fixture → index `fixture.index.finished` (`12`) records, keys `desarrollo`, `comercial`

PlanView.on_resize
req: LLR-5841.2, LLR-5841.3
in: Resize event
out: None
func: NEW: re-applies the width tier and the field height (`plan_widths`, `field_height`), then `_paint`
module: taskboard/plan_view.py
examples: (TC-6806) 196×62 → 80×24 → field `24`, chip `7`, gantt `40`, end `6` (`layout.80x24`)

PlanView.on_text_area_changed
req: LLR-5842.7, LLR-5847.1
in: TextArea.Changed event
out: None
func: NEW: on every text change: holds the text as the draft (`plan_drafts[key] = {"text", "project"}`) FIRST, then the field height, then (re)arms the one-shot `constants.idle_ms` timer that calls `_preview`; no reading here
module: taskboard/plan_view.py
modify: [Data: TaskboardApp.plan_drafts] (replace)
examples: (TC-6844) `QA` typed on line 10 → before the idle, `plan_drafts[(<dev path>, "p-globex")]["text"]` holds it
examples: (TC-6818) `scenarios.burst.keys` with no pause → one `_preview`, after the last key; line 10's chip `burst.final_chip` (`4d`)

PlanView.on_text_area_selection_changed
req: LLR-5843.3, LLR-5852.2
in: TextArea.SelectionChanged event
out: None
func: NEW: the cursor moved: `_paint` only (the cursor line's background and the read-back); no re-read
module: taskboard/plan_view.py
examples: (TC-6823) cursor to line 7 of `scenarios.late.text` → read-back `scenarios.late.readback`

PlanView._preview
req: LLR-5842.7, LLR-5842.8, LLR-5843.6, LLR-5844.2
in: (none)
out: None
func: NEW: the idle timer's callback, total: P1 `read_plan(text, today)`, `size_of(step, finished, board_key)` per step, `schedule(steps, sizes, busy, cal, today, deadline)`, the line-kind map, then `_paint`; any exception → the last painted rows kept, `copy.preview_failed` on the Plan's `#statusline`, nothing raised; a success clears that line; reads no file
module: taskboard/plan_view.py
modify: [Data: PlanReading] (replace)
examples: (TC-6818) text `scenarios.typed.text` → 7 rows; line 3 kind task of `Diseño`; header right `scenarios.typed.header_right` (`plan finish Tue Mar 9 · 55 wd · 5 of 7 sizes ~`)
examples: (TC-6870) `schedule` raising `ZeroDivisionError("division by zero")` → status line `copy_examples.preview_failed_zero`, the text and the draft unchanged
examples: (TC-6819) `perf` → the second fastest of 5 ≤ `perf.threshold_s` (`0.10`) s

PlanView.on_date_change
req: LLR-5842.10
in: date today
out: None
func: NEW: called by the shared `_tick` at the date change: the solo slots again from P1 `busy_solo` on the boards as held, the index unchanged, then `_preview`; reads no file
module: taskboard/plan_view.py
modify: [Data: PlanReading] (replace)
examples: (TC-6872) today `date_change.today` (`2026-12-19`) → ruler `date_change.ruler_label` (`today Sat Dec 19`), line 1 from `date_change.first_start` (`2026-12-21`)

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
func: NEW: the cursor's line → P1 `with_size(line, n)` (`n` 1…6) or `with_size(line, None)` (`n` 0); when the result differs, it replaces the line through the field (so the 20,000 cap and the idle preview apply) and the cursor goes to the line's end; else nothing, no character inserted
module: taskboard/plan_view.py
examples: (TC-6834) `alt+5` on `Capacitación` → `Capacitación 5`; header right then `scenarios.sizekey.header_right`
examples: (TC-6835) `alt+0` on `Fase 2 5d` → `keys_on_line.alt0_keeps_number_in_name.after` (`Fase 2 ~`)
examples: (TC-6837) `alt+5` on `  - Mockups` → text unchanged

PlanView.action_solo
req: LLR-5845.4, LLR-5845.5
in: (none)
out: None
func: NEW: the cursor's line → P1 `with_solo(line, True)`, or `with_solo(line, False)` when the first leaves it as it is; replaced through the field when it differs, the cursor at the line's end
module: taskboard/plan_view.py
examples: (TC-6836) `alt+s` on `| Integración con SAP` → `| ! Integración con SAP`; on `!QA` → `QA` (`keys_on_line.alts_drops_solo_unspaced`)

PlanView.action_close
req: LLR-5847.1
in: (none)
out: None
func: NEW: `esc` pops the Plan (the draft is already held by `on_text_area_changed`); the kanban as it was
module: taskboard/plan_view.py
examples: (TC-6844) text `scenarios.typed.text`, `esc` → `plan_drafts[(boards._key(<dev board path>), "p-globex")]["text"]` equals it; the board file's bytes unchanged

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

plan_widths
req: LLR-5841.2, LLR-5841.8
in: int width
out: PlanWidths widths
func: NEW: the width tiers: field 34/30/24, chip 10/9/7, end 7/7/6, gantt the rest after three gutters (at least `constants.gantt_min_cells`, 10); under 80 columns the 80 tier, the terminal clipping the rest
module: taskboard/plan_view.py
examples: (TC-6806) width `196` → field `34`, chip `10`, gantt `142`, end `7`; width `80` → `24`, `7`, `40`, `6` (`layout`)
examples: (TC-6869) width `40` → `24`, `7`, `10`, `6`, `layout_small.40x12.clipped_cells` (`10`) cells past the width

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
examples: (TC-6817) `scenarios.typed` → chip `scenarios.typed.project_row.chip` (`55wd`), end chip `Mar 9`

line_row
req: LLR-5842.1, LLR-5842.2, LLR-5842.3, LLR-5842.4, LLR-5842.5, LLR-5844.7
in: int line_no; PlanReading reading; GanttAxis ax; str hue; PlanWidths widths; date today; bool cursor
out: Text row
func: NEW: one bar row by the line's kind — stage: chip, `views.stage_cells` with fill `━`/`╍`, the `┄` wait run, the `┊` guide, end chip; task: `task`, `╶─╴` on its stage's cells; deadline: `deadline`, `▼`, end chip; problem: `? <message>` cut; plain: the ground; past the text: blank; the empty text's row 1: `copy.hint`; on `cursor_line_bg` when `cursor`
module: taskboard/plan_view.py
examples: (TC-6812) line 1 of `scenarios.typed` → chip `~9d`, `╍` from cell `axis.196x62.rows.Descubrimiento.first_cell` to `last_cell` (`1`–`14`), end chip `Dec 31`
examples: (TC-6813) line 7 → chip `~5d !`, `┄` from the cell of `rows[QA].would_start` (`2027-02-10`) to the cell before `2027-02-15`
examples: (TC-6815) line 10 of `scenarios.deadline` → chip `deadline`, `▼`, end chip `Mar 26`

readback_text
req: LLR-5843.3
in: int line_no; PlanReading reading; int width
out: Text row
func: NEW: `▸ ` (accent) and the cursor line's words by kind (stage, task, deadline, problem, plain), the wait named by `Row.behind`, every name through `views._plain_line` and a literal piece, cut with `…` to the width
module: taskboard/plan_view.py
examples: (TC-6823) line 2 of `scenarios.typed` → `scenarios.typed.readback`; line 7 of `scenarios.late` → `scenarios.late.readback` (`… · waits 3 wd: App móvil · QA is solo too`)

verdict_rows
req: LLR-5843.4
in: PlanReading reading; int width
out: list[Text] rows
func: NEW: the PLAN rule `copy.rule_plan` and the two verdict rows for no deadline / fits / short (P1's `fits`, `latest_start`, `short`); short with `latest_start` None → `copy.no_clear` in place of `it needed to start …`
module: taskboard/plan_view.py
examples: (TC-6824) `scenarios.late` → `scenarios.late.verdict`; `scenarios.deadline` → `scenarios.deadline.verdict`
examples: (TC-6824) `scenarios.no_clear` → `scenarios.no_clear.verdict` (`no start day clears the solo slots · from today it ends Tue Jan 4`)

wait_rows
req: LLR-5843.5
in: PlanReading reading; list slots; int width
out: list[Text] rows
func: NEW: one `┄ <stage> waits <w> wd: <behind> is solo too (<Mon D> instead of <Mon D>)` per waiting row; `<behind>` is P1's `Row.behind` (I-P1-5), the second date `dates.add_workdays(start, −wait, cal)` (IP-5)
module: taskboard/plan_view.py
examples: (TC-6825) `scenarios.typed` → `scenarios.typed.waits` (`┄ QA waits 3 wd: App móvil · QA is solo too (Feb 15 instead of Feb 10)`)

where_rows
req: LLR-5844.1, LLR-5844.3
in: PlanReading reading; str board_name; int unreadable; int width
out: list[Text] rows
func: NEW: the WHERE rule and one row per estimated step (name cut to 22, `~<n>d`, the source by rung — the board rung names `Finished.board`, item (j) — every stored name through `views._plain_line`, the detail dropped when it does not fit), then `copy.unreadable_one`/`unreadable_many` when `unreadable` ≥ 1; nothing without an estimated step
module: taskboard/plan_view.py
examples: (TC-6826) `scenarios.typed` → `scenarios.typed.where` (5 rows)
examples: (TC-6828) unreadable `2` → last row `copy_examples.unreadable_two`

slot_rows
req: LLR-5844.4
in: list slots; GanttAxis ax; PlanWidths widths; date today
out: list[Text] rows
func: NEW: one row per P1 `busy_solo` interval: `! <label>` (`!` in hd; the label through `views._plain_line`), the slot's bar through `views.stage_cells`, end chip
module: taskboard/plan_view.py
examples: (TC-6829) `scenarios.typed.busy_rows` → `! App móvil · QA`, end chip `Feb 12`
examples: (TC-6842) a slot of project `plain_line.stored` → label `plain_line.slot_label` on one row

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
func: NEW: the HOW TO WRITE IT rule and the seven `copy.cues` rows (the typed form bright, cut to 18; the words mut), the `Phase 2 ~` row among them (R-OWN-8-1, item (k); English cue, R-E4-B8-13)
module: taskboard/plan_view.py
examples: (TC-6832) width `196` → 8 rows, the second `  Diseño              a stage; with no size it takes one from finished stages (~)`, the fourth `  Phase 2 ~           a name that ends in a number: ~ takes the size from history` (no second person, E4-P23-5)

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
req: LLR-5844.2, LLR-5844.3, LLR-5844.8
in: TaskboardApp app
out: tuple(list quads, int unreadable) boards
func: NEW: `(key, name, board, models.board_calendar(board))` (I-P1-3) for the open board as held (`_real_board()`; key its registry id, or its path when unlisted) and for every other active registry board that `read_board_quiet` reads (one read each, regular files only; a FIFO is `file unreadable`, never opened), and the count of the others
module: taskboard/plan_view.py
examples: (TC-6828) the fixture's registry plus one board raising `PermissionError` → three quads, unreadable `1`
examples: (TC-6871) a board whose file holds `quiet_calendar.stored_settings` → its calendar keeps `2027-02-01` a working day

TaskboardApp.action_plan
req: LLR-5840.1, LLR-5840.2, LLR-5840.3, LLR-5840.4, LLR-5840.5, LLR-5847.2
in: (none)
out: None
func: NEW (`p`): `_board_wide_refusal("Plan")`; not the kanban → `copy.refuse_not_kanban`; the project — the focused one, else the selected card's — absent → `copy.refuse_no_project`; with a stage → `copy.refuse_has_stages`; else push `PlanView(project_id, boards._key(board.path), plan_drafts.get(key, {}).get("text", ""))`, key `(boards._key(self.board.path), project_id)` (E5-B8-4, LLR-5847.3)
module: taskboard/app.py
examples: (TC-6800) kanban, `Accesos a SAP` selected → `PlanView` for `p-globex` on top
examples: (TC-6803) `Pruebas de carga` selected → `copy_examples.refuse_has_stages`

TaskboardApp.check_action
req: LLR-5845.6
in: str action; tuple parameters
out: bool? allowed
func: CHANGED: `PlanView` joins the screens that hold the seat: while it is on the stack only `quit` of the seat acts
module: taskboard/app.py
examples: (TC-6838) the Plan on the stack, action `cursor` → `False`; action `kanban_sort` → `False`; action `quit` → `True` (what quit then asks is P3's)

TaskboardApp._tick
req: LLR-5841.6, LLR-5842.10
in: TaskboardApp self
out: None
func: CHANGED (P2's lines; P0 edits the same function, IP-7): besides the default screen's `#ribbon`, updates the top screen's `#ribbon` when the top screen is not the default one; at the date change, calls `on_date_change(today)` on a `PlanView` on the stack
module: taskboard/app.py
examples: (TC-6810) the Plan on top, the clock one second later → the Plan's clock row shows the new second
examples: (TC-6872) the date moves to `date_change.today` → the Plan's ruler reads `date_change.ruler_label`

read_board_quiet
req: LLR-5844.8
in: Path path
out: tuple(Board? board, str state) read
func: CHANGED: the unsaved board it builds keeps the file's stored `settings` when that is an object (else none), so `models.board_calendar` gives the board's own calendar; still one `read_text`, no write, regular files only (P0's notice reads it too: no change for it beyond the settings)
module: taskboard/app.py
examples: (TC-6871) a file whose settings are `quiet_calendar.stored_settings` → `board.settings` equal to them; `board_calendar(board)` holds `2027-02-01` as a working day
examples: (TC-6828) a FIFO path → `(None, "file unreadable")`, never opened

render_swimlanes
req: LLR-5840.7
in: Board board; bool show_archived; str? selected_id; date? today
out: Text lines
func: CHANGED: the empty-board hint reads `views_hints.after` (`  (no projects — press 'Q' to add one)`)
module: taskboard/views.py
examples: (TC-6868) a board with no project → the hint row `views_hints.after`

_kanban_matrix
req: LLR-5840.7
in: Board board; bool show_archived; str? selected_id; date today; int w; int height; dict line_map
out: list[str] lines
func: CHANGED: the empty-board hint reads `views_hints.after`
module: taskboard/views.py
examples: (TC-6868) a board with no project, matrix layout → the hint row `views_hints.after`

_stage_cells
req: LLR-5842.1, LLR-5842.9
in: GanttAxis ax; object stage; str tone; date? today = None; str? state = None; str fill = "━"
out: list[tuple(str, str)] cells
func: CHANGED: the cells between `┣` and `┫` take `fill` (default `━`, every shipped caller unchanged)
module: taskboard/views.py
examples: (TC-6820) the stage gantt of Portal Acme at 196×62 → byte-identical to the base
examples: (TC-6812) fill `╍` for `Diseño` on `axis.196x62` → `┣╍╍╍╍╍╍╍╍╍╍╍╍╍┫` on cells `axis.196x62.rows.Diseño.first_cell`–`last_cell` (`18`–`32`)

stage_cells
req: LLR-5842.1, LLR-5844.4, LLR-5844.5
in: GanttAxis ax; date start; date end; str tone; date today; str fill = "━"; date? closed = None
out: list[tuple(str, str)] cells
func: NEW: the public name of the one bar drawing for two dates: a `Stage` stub over `_stage_cells`; `closed`, when given, is the day an overdue active stage's `┅` overrun reaches (R-E4-B8-16)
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
desc: NEW: the Plan's reading of its text: `text`, `plan` (P1 `PlanText`), `sizes`, `schedule`, `kinds` (line number → stage / task / deadline / problem), `finished` (the index, built once on mount) and `slots` (P1 `busy_solo`, on mount and at the date change); replaced by each `_preview`

[Data: TaskboardApp.plan_drafts]
in: dict[tuple[str, str], dict]
desc: NEW: the session's drafts keyed by `(boards._key(app.board.path), project_id)` (E5-B8-4, LLR-5847.3), each `{"text", "project"}` (`draft_key`); written on every text change before the preview (R-E3-B8-9); P3 adds `kept` (the keep) and reads them for the quit question; never written to a file

[Interface: KEYMAP seat]
desc: CHANGED: `Key("p", "p", "plan", "Plan", group="misc", bar=False)` (`seat.p`); the `Q` row is P3's
offers: (TC-6800) "p Plan" → TaskboardApp.action_plan

[Interface: Plan key line]
desc: NEW: `PlanView`'s priority bindings and the key line `key_line.pairs`; `↵` is the field's own newline; `ctrl+s` is bound here, and its action `PlanView.action_keep` is P3's node (`[Outside: P3 keep]`)
offers: (TC-6833) "ctrl+s Keep" → PlanView.action_keep
offers: (TC-6844) "esc Close · the draft waits" → PlanView.action_close
offers: (TC-6834) "alt+1…6 Size" → PlanView.action_size
offers: (TC-6835) "alt+0 Size from history ~" → PlanView.action_size
offers: (TC-6836) "alt+s Solo" → PlanView.action_solo

[Outside: P1 plan.py]
desc: owned by P1 (interfaces.md §P1→P2 as amended): `read_plan(text, today) -> PlanText` (`Step.task_lines`, `PlanText.deadline_line`), `finished_stages(quads)` over `(key, name, Board, Calendar)` (I-P1-3), `size_of(step, finished, board_key) -> Size` (I-P1-8), `busy_solo(board, project_id, today)` (I-P1-4), `schedule(steps, sizes, busy, cal, today, deadline) -> Schedule` (`Row.behind`, I-P1-5; `latest_start` None when no day clears), `with_size(line, days | None)` and `with_solo(line, on)` (I-P1-7)

[Outside: P3 keep]
desc: owned by P3 (`incP3/graph-P3.cw.md`): `PlanView.action_keep` (the `ctrl+s` hook), `TaskboardApp.keep_plan`, the `plan` undo branch, the quit question and `Q`

[Outside: P0 tray and status line]
desc: owned by P0: P0's `StatusRow` (`#statusline` + `#counter`) the Plan yields, and the toast on the Plan's clock row (I-P0-3, R-E3-B8-4); no `y` hint on the Plan

[I/O: other board files]
desc: every other active board's JSON, read once each at the Plan's opening through `read_board_quiet` (regular files only); the Plan writes no file and reads none while open

## Edges

[Interface: KEYMAP seat] ──▶ TaskboardApp.action_plan
TaskboardApp.action_plan ──▶ TaskboardApp._board_wide_refusal
[Data: TaskboardApp.plan_drafts] ──▶ TaskboardApp.action_plan
TaskboardApp.action_plan ──▶ PlanView.__init__
PlanView.on_mount ──▶ readable_boards
readable_boards ──▶ read_board_quiet
[I/O: other board files] ──▶ read_board_quiet
[Outside: P1 plan.py] ──▶ PlanView.on_mount
[Outside: P1 plan.py] ──▶ PlanView._preview
[Outside: P1 plan.py] ──▶ PlanView.on_date_change
[Outside: P1 plan.py] ──▶ PlanView.action_size
[Outside: P1 plan.py] ──▶ PlanView.action_solo
PlanView.on_text_area_changed ──▶ [Data: TaskboardApp.plan_drafts]
PlanView.on_text_area_changed ──▶ PlanView._preview
when: `constants.idle_ms` ms pass with no key
PlanView._preview ──▶ [Data: PlanReading]
PlanView._preview ──▶ PlanView._paint
TaskboardApp._tick ──▶ PlanView.on_date_change
when: the date changed and a Plan is on the stack
PlanView.on_date_change ──▶ PlanView._preview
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
readback_text ──▶ _plain_line
where_rows ──▶ _plain_line
slot_rows ──▶ _plain_line
board_rows ──▶ _plain_line
readback_text ──▶ fit
PlanArea._on_paste ──▶ clean_paste
[Interface: Plan key line] ──▶ [Outside: P3 keep]
[Interface: Plan key line] ──▶ PlanView.action_size
[Interface: Plan key line] ──▶ PlanView.action_solo
[Interface: Plan key line] ──▶ PlanView.action_close
[Outside: P0 tray and status line] ──▶ PlanView.compose
TaskboardApp._tick ──▶ PlanView.compose
when: the top screen holds a `#ribbon` (the Plan's clock row)
