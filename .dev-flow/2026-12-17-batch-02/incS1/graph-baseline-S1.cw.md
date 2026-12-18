# Code-Wire baseline — incS1 — the when strip and the week shift as the code stands

The code incS1 touches, as it stands on this snapshot before incS1: the key seat, the app's
compose, check_action, cascade and refresh path, `models.apply_plan`, and the reusable seats
the new code builds on (the date parser/refusal, the one cascade planner, snapshot/restore,
the cascade toast, the undo stack and clip). `strip.py` does not exist today; `KEYMAP` has
the `d,delete` delete row and no `d`, `w` or `W` row; `apply_plan` skips a missing start.
TODAY Friday 2026-12-11.

## Nodes

KEYMAP
req: LLR-5651.1, LLR-5651.2, LLR-5659.4
in: none
out: tuple[Key, ...] rows
func: the one key seat tuple as it stands: row `Key("d,delete", "d", "delete", "Del", primary=True, group="task")` is the only `d` row and the delete row; no `d`, `w` or `W` action row exists; `enter` is details, `escape` is focus_exit in kanban/gantt/setup
module: taskboard/keymap.py
examples: (TC-6101) raw `KEYMAP` → delete row keys `d,delete`, show `d`, action `delete`, label `Del`, primary True, group `task`
examples: (TC-6102) raw `KEYMAP` → no row shows `d`, `w` or `W`; `fit_bar(400, "gantt")` shows none of them
examples: (TC-6136) raw `KEYMAP` → `d` aliases `delete`, so pressing `d` on a selected task opens the delete confirmation

app_bindings
req: LLR-5651.1
in: none
out: list[Binding] bindings
func: generates `TaskboardApp.BINDINGS` from KEYMAP, one Binding per row carrying keys, action, label and priority; today it mirrors the `d,delete` delete row and has no `due`, `week_later` or `week_earlier` binding
module: taskboard/keymap.py
examples: (TC-6101) current `KEYMAP` → BINDINGS holds keys `d,delete` with action `delete`; no binding action `due`, `week_later` or `week_earlier`

fit_bar
req: LLR-5651.2
in: int width; str view; str layer = "more"
out: tuple(list[tuple[str, str]] entries, int dropped)
func: `(entries, dropped)` the key bar draws for `view` at `width`, taking the seat's per-view keys and dropping words then keys as width shrinks; today no `d`/`w`/`W` row exists to show
module: taskboard/keymap.py
examples: (TC-6102) width `400`, view `gantt` → entries hold no key `d`, `w` or `W`

apply_plan
req: LLR-5658.1
in: Board board; Plan plan
out: None
func: writes `plan.moved` dates onto each task still on the board: today `if t.start_date is not None and s:` writes the start only when the task already had one, then `if d:` writes the due; a vanished task is skipped and every other field stays untouched
module: taskboard/models.py
examples: (TC-6132) `fixed7` board (Solo start `None`, due `2026-12-18`), plan start `2026-12-18` and due `2026-12-18` → applied start `None`, due `2026-12-18` (examples.json fixed7.base_applied)
examples: (TC-6132) plan.moved names a task no longer on the board → that task is skipped, no error

TaskboardApp.compose
req: LLR-5652.1
in: TaskboardApp self
out: ComposeResult widgets
func: yields VerticalScroll `#viewport` holding BoardView `#board`, then Vertical `#statusbar` holding Ribbon `#ribbon` and KeyBar `#keybar`; no strip widget exists today and no modal is mounted
module: taskboard/app.py
examples: (TC-6103) main screen at 118×30 → widget tree holds `#viewport` and `#statusbar`, no when strip and no `ModalScreen`

TaskboardApp.check_action
req: LLR-5652.3, LLR-5659.1
in: TaskboardApp self; str action; tuple[object, ...] parameters
out: bool? allowed
func: current guards only: blocks capture under the home, global special keys under modals, SEAT_ACTIONS behind home/agenda/people/marks/added list/capture (only `quit` allowed there), and cursor/hmove/toggle_presentation/boards/chain_toggle/task_move_board over a pushed screen; there is no open-strip guard today
module: taskboard/app.py
examples: (TC-6133) main screen, no modal and no strip, action `delete` → allowed True
examples: (TC-6105) BoardsHome on screen_stack, action `delete` → allowed False; action `quit` → allowed True
examples: (TC-6136) modal screen on screen_stack, action `cursor` → allowed False

TaskboardApp._apply_cascade
req: LLR-5655.1, LLR-5656.1, LLR-5656.2
in: TaskboardApp self; Task task; int sd; int dd; str? mode = None; bool say_solo = True
out: None
func: the one date-move seat today: plan_move against resolved mode, snapshot, apply_plan, append ONE cascade undo entry, save_atomic when more than one task moves else save, refresh_view, then `self.notify(self._cascade_toast(task, plan, sd), title="Move", markup=False)` when `say_solo` or others move or new conflicts
module: taskboard/app.py
examples: (TC-6119) sd `0`, dd `8` on Design system at width 118 → moved map examples.json echo.due_fri.moved, notify text `toasts.due_fri_118`
examples: (TC-6124) sd `7`, dd `7` on Design system → moved map examples.json week.week_later.moved, notify text `week.week_later.toast_118`
examples: (TC-6125) sd `-7`, dd `-7` on Design system → moved map examples.json week.week_earlier.moved, notify text `week.week_earlier.toast_118`

TaskboardApp._cascade_toast
req: LLR-5655.1, LLR-5656.1
in: TaskboardApp self; Task task; Plan plan; int sd = 0
out: str toast
func: builds the plain-text move outcome ladder at screen width: `▌<title> due <Mon D> (<±N> wd)` or `starts <Mon D>`, push/flag clause, project past-due clause, ends clause, `u undo` and optional `m` label, shortening title/name words and fitting the row to width
module: taskboard/app.py
examples: (TC-6119) plan due_fri on Design system at width `118` → toast `▌Desig… due Dec 18 (+6 wd) · pushed 3 +5 wd each · Client +9 wd past ◆ · ends Dec 24 → Dec 31 · u undo · m`
examples: (TC-6119) plan due_fri on Design system at width `80` → toast `▌Desig… due Dec 18 (+6 wd) · pushed 3 +5 wd each · Client +9 wd past ◆ · ends D…`
examples: (TC-6124) plan week_later on Design system at width `118` → toast `▌Desig… due Dec 17 (+5 wd) · pushed 3 +4 wd each · Client +8 wd past ◆ · ends Dec 24 → Dec 30 · u undo · m`
examples: (TC-6124) plan week_later on Design system at width `80` → toast `▌Desig… due Dec 17 (+5 wd) · pushed 3 +4 wd each · Client +8 wd past ◆ · ends D…`
examples: (TC-6124) plan week_later on Review the work at width `80` → toast `▌Revie… due Dec 25 (+5 wd) · Client +5 wd past ◆ · ends Dec 24 → Dec 25 · u und…`
examples: (TC-6124) plan week_later on Launch at width `80` → toast `▌Launch due Dec 31 (+5 wd) · Client +9 wd past ◆ · ends Dec 24 → Dec 31 · u und…`
examples: (TC-6125) plan week_earlier on Design system at width `118` → toast `▌Design system due Dec 3 (-5 wd) · u undo · m change for this move`

TaskboardApp.refresh_view
req: LLR-5654.6
in: TaskboardApp self
out: None
func: validates focus, selects first, tracks the gantt group, renders the current view into `#board` at widget sizes, scrolls selection into view, heals chainmap selection and stamps `_last_render_date`; no strip echo is recomputed or cut today
module: taskboard/app.py
examples: (TC-6118) repaint on a board with a selection → `#board` update runs; no when strip echo exists to cut

TaskboardApp.action_delete
req: LLR-5651.1, LLR-5659.4
in: TaskboardApp self
out: None
func: returns when no task is selected or `_refuse(task, "delete")`; pushes `ConfirmModal(f"Delete '{task.title}'?")` with callback `_on_delete`; unchanged delete path kept
module: taskboard/app.py
examples: (TC-6136) selected Design system + `delete` → confirmation `Delete 'Design system'?`
examples: (TC-6101) selected Design system + `d` today → the same `Delete 'Design system'?` confirmation (seat aliases `d,delete`)

TaskboardApp.action_due_bump
req: LLR-5655.1
in: TaskboardApp self; int delta
out: None
func: `+`/`-`: moves selected task's due one working day with `add_workdays` from stored due or today, then calls `_apply_cascade(task, 0, (target - base).days)`; unchanged, not touched by incS1
module: taskboard/app.py
examples: (TC-6119) selected Design system (due `2026-12-10`), delta `1` → base `2026-12-10`, target `2026-12-11`, calls cascade sd `0`, dd `1`

TaskboardApp._snapshot
req: LLR-5655.3
in: TaskboardApp self; Task task; bool deleted = False
out: dict entry
func: snapshots `_UNDO_FIELDS` verbatim (phase, phase_changed, priority, blocked, due_date, archived, pinned, depends_on copy, start_date, milestone) in `{"task_id", "fields"}`; delete adds the full task and index; a single-task snapshot restores clears and direct sets through `start_date`/`due_date`
module: taskboard/app.py
examples: (TC-6121) Design system (start `2026-12-08`, due `2026-12-10`) → entry fields start_date `2026-12-08`, due_date `2026-12-10`
examples: (TC-6120) Write notes (start `None`, due `None`) → entry fields start_date `None`, due_date `None`

TaskboardApp.action_undo
req: LLR-5655.1, LLR-5655.2, LLR-5655.3
in: TaskboardApp self
out: None
func: pops the newest undo entry: cascade restores every moved task's dates via `restore` and saves atomically when more than one task moved; single-task entry restores fields (start_date/due_date included) or re-inserts a deleted task; undo pushes nothing
module: taskboard/app.py
examples: (TC-6119) after cascade due_fri, one `u` → every moved task's prior dates restored, Design system due back `2026-12-10`
examples: (TC-6120) after direct set today on Write notes, one `u` → due_date back `None`
examples: (TC-6121) after clear due on Send invoice, one `u` → due_date back `2026-12-30`

TaskboardApp.selected_task
req: LLR-5652.2
in: TaskboardApp self
out: Task? task
func: property returning `board.task_by_id(selected_task_id)`: the selected task or `None` when the id is `None` or names no task
module: taskboard/app.py
examples: (TC-6104) selected_task_id `None` on a board with tasks → task `None`
examples: (TC-6103) selected_task_id naming Design system → task Design system

plan_move
req: LLR-5655.1, LLR-5656.1
in: Board board; str task_id; int start_delta; int due_delta; str mode; date today
out: Plan plan
func: pure planner: moves the task and its cascade per mode (flag/push_delta/together/push), a milestone ignores `start_delta`, an absent date uses `today` as base when its delta is nonzero, and it computes shifts, overlaps, project finish before/after and `lead_wd`; writes nothing
module: taskboard/models.py
examples: (TC-6119) t-design sd `0`, dd `8`, mode `push_delta`, today `2026-12-11` → moved map echo.due_fri.moved, lead_wd `6`
examples: (TC-6124) t-design sd `7`, dd `7` → moved map week.week_later.moved, outcome `week.week_later.toast_118`
examples: (TC-6125) t-design sd `-7`, dd `-7` → moved map week.week_earlier.moved

resolve_mode
req: LLR-5655.1
in: Board board; str task_id; str? override = None
out: str mode
func: returns `override` when it is a known mode, else the task's project `extra["date_links"]` when valid, else default `push_delta`
module: taskboard/models.py
examples: (TC-6119) t-design in Client A portal with no date_links and no override → mode `push_delta`

project_end
req: LLR-5654.3
in: Board board; str? project_id; dict? moved = None
out: date? end
func: project plan finish: latest readable due among open non-archived tasks of the project; `moved` overrides a task's stored pair wholesale; `None` or unknown project id returns `None` (Inbox never scanned)
module: taskboard/models.py
examples: (TC-6115) p-portal on the fixture board → end `2026-12-24` (the `ends Dec 24` before due_fri)
examples: (TC-6115) p-portal with the due_fri moved map → end `2026-12-31` (echo.due_fri ends `Dec 24 → Dec 31`)
examples: (TC-6116) p-clear with Send invoice's due cleared → end `None` (echo.due_clear ends `Dec 30 → no due`)

snapshot
req: LLR-5655.1
in: Board board; Plan plan
out: dict snap
func: maps each moved task id still on the board to its stored `(start_date, due_date)` pair for one undo step; a vanished task is skipped
module: taskboard/models.py
examples: (TC-6119) due_fri plan → t-design pair `2026-12-08`, `2026-12-10`; t-launch pair `2026-12-24`, `2026-12-24`

restore
req: LLR-5655.1
in: Board board; dict snap
out: None
func: writes each snapshot pair back onto the task still on the board; a vanished task is skipped
module: taskboard/models.py
examples: (TC-6119) snapshot pair t-design (`2026-12-08`, `2026-12-10`) → task dates restored to those values

parse_iso
req: LLR-5654.1
in: str? value
out: date? parsed
func: lenient ISO date parse: blank or bad input returns `None`, never raises
module: taskboard/models.py
examples: (TC-6113) value `2026-12-10` → parsed `2026-12-10`; value `None` → parsed `None`

_md
req: LLR-5654.1
in: date d
out: str label
func: `f"{d:%b} {d.day}"`, the `<Mon D>` date label
module: taskboard/models.py
examples: (TC-6113) date `2026-12-18` → label `Dec 18` (date_words.fri.md)
examples: (TC-6116) date `2026-12-30` → label `Dec 30`

read_date_word
req: LLR-5653.1, LLR-5657.4, LLR-5657.5
in: str text; date today
out: date? when
func: the one date-word parser: case and space normalized, printable ASCII only, today/tomorrow/eom/+Nd/+Nw/ISO/weekday/month-and-day; raises DateWordError for anything else or a day outside the 20-year bound; `None` for empty text
module: taskboard/dates.py
examples: (TC-6106) today `2026-12-11`: `fri` → `2026-12-18`; `+3d` → `2026-12-14`; `+2w` → `2026-12-25`; `jan 11` → `2027-01-11`; `eom` → `2026-12-31`; `today` → `2026-12-11`; `tomorrow` → `2026-12-12`; `2026-12-18` → `2026-12-18`; `friday` → `2026-12-18`; `dec 25` → `2026-12-25` (all in date_words)
examples: (TC-6109) text `blob` → raises DateWordError
examples: (TC-6130) text `mañana` → raises DateWordError (non-ASCII refused)
examples: (TC-6131) text `+9999d` → raises DateWordError (outside the 20-year bound)

refusal_notice
req: LLR-5653.4, LLR-5657.4, LLR-5657.5
in: str field; str text
out: str notice
func: exact refusal notice: trims outer spaces; full quoted form when text is at most 32 chars and holds no Cc control, else short form drops the text; tail is `use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`
module: taskboard/dates.py
examples: (TC-6109) field `due`, text `blob` → `Not a date: due "blob" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD` (echo.refused.text)
examples: (TC-6130) field `due`, text `mañana` → `Not a date: due "mañana" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD` (hostile.ime.refusal)
examples: (TC-6127) field `due`, text 200 `x` chars → short `Not a date: due — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD` (hostile.long.echo.text)

clip
req: LLR-5655.3
in: str s; int w
out: str clipped
func: cuts text to `w` cells with a visible `…` as the last cell when over width; empty string for `w <= 0`
module: taskboard/views.py
examples: (TC-6119) title `Send invoice`, w `40` → `Send invoice` (the title in toasts.clear_due)

## Entities

[Data: TaskboardApp.selected_task_id]
in: str?
desc: id of the selected task or None; read by selected_task and refresh_view and written by navigation/delete

[Data: TaskboardApp._undo_stack]
in: list[dict]
desc: session LIFO of pre-mutation snapshots; cascade entries and single-task entries; read and written by _apply_cascade and action_undo

[Data: TaskboardApp.screen_stack]
in: list[Screen]
desc: Textual's screen stack; check_action reads it to see modal/home screens; compose mounts the main screen

## Edges

KEYMAP ──▶ app_bindings
KEYMAP ──▶ fit_bar
TaskboardApp.compose ──▶ [Data: TaskboardApp.screen_stack]
TaskboardApp.check_action ──▶ [Data: TaskboardApp.screen_stack]
TaskboardApp.refresh_view ──▶ [Data: TaskboardApp.selected_task_id]
TaskboardApp.selected_task ──▶ [Data: TaskboardApp.selected_task_id]
TaskboardApp.action_delete ──▶ TaskboardApp.selected_task
TaskboardApp.action_delete ──▶ TaskboardApp._snapshot
TaskboardApp.action_due_bump ──▶ TaskboardApp.selected_task
TaskboardApp.action_due_bump ──▶ TaskboardApp._apply_cascade
TaskboardApp._apply_cascade ──▶ plan_move
TaskboardApp._apply_cascade ──▶ resolve_mode
TaskboardApp._apply_cascade ──▶ snapshot
TaskboardApp._apply_cascade ──▶ apply_plan
TaskboardApp._apply_cascade ──▶ TaskboardApp._cascade_toast
TaskboardApp._apply_cascade ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp._cascade_toast ──▶ _md
TaskboardApp.action_undo ──▶ restore
TaskboardApp.action_undo ──▶ [Data: TaskboardApp._undo_stack]
plan_move ──▶ project_end
plan_move ──▶ parse_iso
project_end ──▶ parse_iso
