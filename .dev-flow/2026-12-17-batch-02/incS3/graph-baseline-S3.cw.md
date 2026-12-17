# Code-Wire baseline — incS3 — the status-line slice as the code stands at `a5fb5e6`

The code incS3 touches, as it stands on the base (incS3 not yet merged): the app's statusbar
composition and board switch, the milestone-offer/link-migration/per-phase/milestone/link/cascade
outcome sites, the undo confirmations and the reusable helpers the new status line builds on
(`views.vis`, `views.clip`, `models.strip_controls`, `Ribbon.update_clock`, `keymap.key_bar_plain`).
TODAY Friday 2026-12-11. Values are read from `incS3/examples/examples.json`.

## Nodes

Ribbon.update_clock
req: LLR-5671.5
in: Ribbon self; datetime? now = None
out: str markup
func: builds the clock row markup — local HH:MM:SS, `%a %d %b %Y`, ISO week, and the two city clocks — updates the widget and returns the markup; unchanged by incS3
module: taskboard/ribbon.py
examples: (TC-6185) frozen instant 2026-12-11 12:34:56 → plain text ` 12:34:56 · Fri 11 Dec 2026 · W50 · Mexico City 12:34 · New York 13:34 ` of `71` cells (examples.json `clock.plain`, `clock.width_cells`)

keymap.key_bar_plain
req: LLR-5671.5, LLR-5679.1
in: int width; str view; str layer = "more"
out: str plain
func: exactly what the key bar shows at `width` cells: the shipped `fit_bar` degradation and overflow count; unchanged by incS3 (the incS3 examples and thresholds are on the post-incS1 tree, where incS1's `d`/`w`/`W` rows and `del` delete show)
module: taskboard/keymap.py
examples: (TC-6214) width `116`, view `swimlanes`, layer `primary` → `? Map  ; More  q Quit  B Boards  1 Lanes  2 Agenda  3 Gantt  4  5  6  7  8  9  0  ↵  a  e  del  d  L  O  ⇥  H  ↓  ↑`
examples: (TC-6214) width `116`, view `swimlanes`, layer `more` → `?  ;  q  B  1  2  3  4  5  6  7  8  9  0  ↵  a  e  del  d  L  x  X  v  u  t  T  O  M  [  ]  !  b  +  -  m  w  W +6`

views.vis
req: LLR-5675.5, LLR-5679.2
in: str s
out: int cells
func: the display-cell width of plain text with Rich `cell_len`: a wide glyph counts 2 cells, a combining mark 0; unchanged by incS3
module: taskboard/views.py
examples: (TC-6201) text `重新设计发票导出流水线并覆盖所有区域办公室和子公司的审计准备工作 don… · u undo` → `78` cells (examples.json `wide.cell_width_80`) while its codepoint count is `46`

views.clip
req: LLR-5675.2, LLR-5675.3
in: str s; int w
out: str clipped
func: cuts `s` on a glyph boundary to `w - 1` cells followed by `…` when its `views.vis` width exceeds `w`, else returns it whole; the cut rule the status line reuses
module: taskboard/views.py
examples: (TC-6198) long outcome text, room `107` → `Rebuild the invoicing export pipeline for the regional offices across every warehouse, subsidiary and dist…`
examples: (TC-6199) long no-undo text, room `116` → `Undone — Rebuild the invoicing export pipeline for the regional offices across every warehouse, subsidiary and dist…`

models.strip_controls
req: LLR-5676.3
in: object value
out: object cleaned
func: removes every C0 byte except tab and newline, DEL and every C1 byte from a str; returns non-str values unchanged; CR is removed, tab and newline kept
module: taskboard/models.py
examples: (TC-6204) `Fix\r\nbug\x07\tnow` → `Fix\nbug\tnow` (CR and BEL removed, newline and tab kept)

TaskboardApp.compose
req: LLR-5671.1, LLR-5671.2
in: TaskboardApp self
out: ComposeResult
func: yields the viewport `VerticalScroll` with `BoardView`, then `#statusbar` holding only `Ribbon(id="ribbon")` over `KeyBar(id="keybar")`; no status line row and no inline `#statusbar` CSS today
module: taskboard/app.py
examples: (TC-6181) app at 194×29 → `#statusbar` height `2` (examples.json `statusbar.height_before`), viewport `27` rows (`statusbar.viewport_rows_before`), only `#ribbon` and `#keybar` inside

TaskboardApp.switch_board
req: LLR-5673.2
in: TaskboardApp self; str bid
out: None
func: opens another registered board in place, resets per-board session state (`board`, selection, search, undo stack, gantt group, team state, setup, last history error) and reopens; no status line exists, so nothing is cleared for it
module: taskboard/app.py
examples: (TC-6191) an outcome shown on board A then `switch_board` to board B → the reset per-board state starts over; no status line outcome is kept or cleared (no `#statusline` widget exists yet)

TaskboardApp._on_offer_answered
req: LLR-5677.5, LLR-5674.1, LLR-5674.4
in: TaskboardApp self; list? chosen
out: None
func: runs the milestone offer; on changes pushes one undo entry, then posts a `Milestones`-titled information toast `Milestones: {n} converted{late} · backup {result.backup} · u undo`; `0 converted` and `Not now` stay information notices and an error stays an error notice
module: taskboard/app.py
examples: (TC-6209) 2 converted, 1 no longer eligible → Toast text `Milestones: 2 converted · 1 no longer eligible · backup board.json.milestones.bak · u undo` (title `Milestones`), no status line
examples: (TC-6194) 0 converted, 1 ineligible → Toast `Milestones: 0 converted · 1 no longer eligible` stays a notice

TaskboardApp._migrate_links
req: LLR-5677.5, LLR-5674.1
in: TaskboardApp self; bool at_switch = False
out: bool ok
func: runs the link migration; on changes pushes one undo entry, then posts a `Dependencies`-titled information toast `Links migrated: {n} task(s) · backup {result.backup} · u undo`; errors stay an error notice (at a switch) or the exit message
module: taskboard/app.py
examples: (TC-6209) 6 changed tasks → Toast text `Links migrated: 6 tasks · backup board.json.links.bak · u undo` (title `Dependencies`), no status line
examples: (TC-6209) 1 changed task → Toast text `Links migrated: 1 task · backup board.json.links.bak · u undo`

TaskboardApp.action_phase_move
req: LLR-5677.2
in: TaskboardApp self; int delta
out: None
func: `[` / `]` moves the selected task one dated phase; when grouped kanban counts the task and the selection changes, posts a toast `{task.title} done · counted in the ✓ rail · u undo`; a gantt done task goes through `_notify_folded`
module: taskboard/app.py
examples: (TC-6206) `]` on grouped kanban finishing `Build component library` and leaving the nav → Toast `Build component library done · counted in the ✓ rail · u undo`, no status line

TaskboardApp._notify_folded
req: LLR-5677.2
in: TaskboardApp self; Task task
out: None
func: tells that a gantt `]` finished a task: a reached milestone posts `{clip(title, 40)} reached · {glyph}{chip} · u undo`, otherwise `{task.title} done · kept on the gantt · u undo`; both through `notify` today
module: taskboard/app.py
examples: (TC-6206) reached milestone `Rate limiting` → Toast `Rate limiting reached · ◇✓ · u undo`
examples: (TC-6206) ordinary task `Build component library` → Toast `Build component library done · kept on the gantt · u undo`

TaskboardApp.action_milestone_toggle
req: LLR-5677.3, LLR-5674.1
in: TaskboardApp self
out: None
func: `M` sets or clears the selected task's milestone; a task with no date posts the `Milestone` warning refusal; clearing posts `{clip(title, 40)} is a task again · u undo`, setting posts `{clip(title, 40)} is a milestone · {glyph} {Mon D}{moved}{late} · {where} · u undo` — both as toasts today
module: taskboard/app.py
examples: (TC-6207) clearing `Rate limiting` → Toast `Rate limiting is a task again · u undo`
examples: (TC-6207) setting `Rate limiting` with due 2026-12-11 → Toast `Rate limiting is a milestone · ◆ Dec 11 · shown on the gantt · u undo`

TaskboardApp.link_tasks
req: LLR-5677.4, LLR-5674.1
in: TaskboardApp self; Task waiter; Task pred
out: bool ok
func: adds `waiter` waits on `pred`; a refusal posts the `Links` warning notice; on success pushes one undo entry and posts `{clip(waiter.title, 40)} waits on {clip(pred.title, 40)} · u undo` as a `Links` toast
module: taskboard/app.py
examples: (TC-6208) `Launch new homepage` waits on `Crash reporting` → Toast `Launch new homepage waits on Crash reporting · u undo`

TaskboardApp.unlink_tasks
req: LLR-5677.4
in: TaskboardApp self; Task waiter; Task pred
out: None
func: removes `waiter` waits on `pred`; on change pushes one undo entry and posts `{clip(waiter.title, 40)} no longer waits on {clip(pred.title, 40)} · u undo` as a `Links` toast
module: taskboard/app.py
examples: (TC-6208) removing the link `Launch new homepage` → `Crash reporting` → Toast `Launch new homepage no longer waits on Crash reporting · u undo`

TaskboardApp._cascade_toast
req: LLR-5677.1
in: TaskboardApp self; Task task; object plan; int sd = 0
out: str text
func: builds the plain-text cascade-move ladder (lead, cascade clause, project slip, ends) and today appends the keys tail with `u undo` before `m change for this move`/`m change`/empty, then degrades with `fit`/`vis` to the screen width
module: taskboard/app.py
examples: (TC-6205) solo `+` on `Build component library` → `▌Build component library due Dec 11 (+1 wd) · ends Dec 10 → Dec 11 · u undo · m change for this move` (examples.json `outcomes.cascade.shipped`)

TaskboardApp._apply_cascade
req: LLR-5677.1, LLR-5677.6
in: TaskboardApp self; Task task; int sd; int dd; str? mode = None; bool say_solo = True
out: None
func: the one date-move seat: plans, snapshots, applies, pushes one multi-task undo entry, saves and refreshes; when it may speak, posts `self._cascade_toast(...)` as a `Move`-titled toast through `notify` today
module: taskboard/app.py
examples: (TC-6205) solo `+` with say_solo True → Toast (title `Move`) `▌Build component library due Dec 11 (+1 wd) · ends Dec 10 → Dec 11 · u undo · m change for this move`, no status line

TaskboardApp.action_undo
req: LLR-5678.1, LLR-5678.2, LLR-5678.3, LLR-5673.3, LLR-5674.2
in: TaskboardApp self
out: None
func: `u` pops the newest undo entry: milestone conversion, link migration, cascade, template insert or single task; each confirmation is an `Undo`-titled information toast (`Milestone conversion undone — the tasks are back as they were`, `Links migration undone — the old links now read as waits.`, `Template insert undone — {n} task(s) removed`, `Undone — {task.title} is back as it was.`); the cascade branch is silent; an empty stack posts `Nothing to undo.` as an information toast
module: taskboard/app.py
examples: (TC-6211) undo a single-task entry → Toast `Undone — Write the migration guide is back as it was.` (title `Undo`)
examples: (TC-6211) undo a milestone-conversion entry → Toast `Milestone conversion undone — the tasks are back as they were`
examples: (TC-6211) undo a link-migration entry → Toast `Links migration undone — the old links now read as waits.`
examples: (TC-6211) undo a template insert of 2 tasks → Toast `Template insert undone — 2 tasks removed`
examples: (TC-6212) undo a cascade entry → silent, no toast
examples: (TC-6213) empty undo stack → Toast `Nothing to undo.` (title `Undo`, severity information)

## Entities

[Data: TaskboardApp._undo_stack]
in: list[dict]
desc: session LIFO of pre-mutation snapshots; cleared on board switch and read/popped by `action_undo`; never a file format

[Interface: statusbar]
desc: bottom-docked `Vertical` holding the ribbon clock row over the key bar; height 2 from `taskboard/taskboard.tcss` today

## Edges

TaskboardApp.compose ──▶ [Interface: statusbar]
TaskboardApp.switch_board ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp._on_offer_answered ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp._migrate_links ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp.action_milestone_toggle ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp.link_tasks ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp.unlink_tasks ──▶ [Data: TaskboardApp._undo_stack]
[Data: TaskboardApp._undo_stack] ──▶ TaskboardApp.action_undo
TaskboardApp.action_phase_move ──▶ TaskboardApp._notify_folded
TaskboardApp._notify_folded ──▶ views.clip
TaskboardApp.action_milestone_toggle ──▶ views.clip
TaskboardApp.link_tasks ──▶ views.clip
TaskboardApp.unlink_tasks ──▶ views.clip
TaskboardApp._cascade_toast ──▶ views.vis
TaskboardApp._apply_cascade ──▶ TaskboardApp._cascade_toast
TaskboardApp._apply_cascade ──▶ [Data: TaskboardApp._undo_stack]
