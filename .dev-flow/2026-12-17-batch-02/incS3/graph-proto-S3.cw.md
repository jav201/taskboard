# Code-Wire prototype — incS3 (ribbon.py, app.py) — one status line under the clock

Only the differences from `graph-baseline-S3.cw.md`. TODAY Friday 2026-12-11; every computed width,
content width, row budget, clock width, outcome room, cut line, wide-glyph line, clean line and
outcome label is read from `incS3/examples/examples.json`. The rulings applied are R-E1-7 (Q1–Q7):
the capture view keeps its notices, the cascade undo stays silent and clears the line, the cascade
line reads `… · m change for this move · u undo`, only main-screen undoable outcomes move, undo
confirmations carry no suffix, the status line keeps a reserved row, and AT-5679 runs on Windows CI.
The one shared interface I-S3-1 (`app.say_outcome(text: str, undo: bool = True)`) is honoured as
pinned; no interface change is proposed.

## Nodes

ribbon.format_outcome
req: HLR-5671, HLR-5675, HLR-5676, HLR-5679, LLR-5671.4, LLR-5675.1, LLR-5675.2, LLR-5675.3, LLR-5675.5, LLR-5676.1, LLR-5676.2, LLR-5676.3, LLR-5679.2
in: str text; bool undo; int width
out: Text line
func: NEW: `width` is the status line's content width (screen width - 2: 194 at 196, 192 at 194, 116 at 118, 78 at 80), and `width <= 0` yields a blank `Text` with no suffix; cleans `text` through `models.strip_controls` and replaces every remaining tab or newline with one space; measures with `views.vis`; when undo is true keeps ` · u undo` whole and cuts the outcome with `views.clip` to `width - 9` cells, else cuts the clean text with `views.clip` to `width`; assembles one markup-inert Rich `Text` with the outcome in `#e6edf3` (`ink`) and the suffix in `#8b98a5` (`mut`), no parser, no accent/over/soon span, never more than one row
module: taskboard/ribbon.py
examples: (TC-6197) text `Build component library done · kept on the gantt`, undo True, width `116` → `Build component library done · kept on the gantt · u undo` (cell width `57`, no `…`; same at widths `194`, `192`, `78`)
examples: (TC-6198) long text, undo True, width `194` → `Rebuild the invoicing export pipeline for the regional offices across every warehouse, subsidiary and distribution centre before the external audit begins in December and the quarterly… · u undo` (cells `194`, ends ` · u undo`)
examples: (TC-6198) long text, undo True, width `192` → `Rebuild the invoicing export pipeline for the regional offices across every warehouse, subsidiary and distribution centre before the external audit begins in December and the quarter… · u undo` (cells `192`, ends ` · u undo`)
examples: (TC-6198) long text, undo True, width `116` → `Rebuild the invoicing export pipeline for the regional offices across every warehouse, subsidiary and dist… · u undo` (cells `116`, ends ` · u undo`)
examples: (TC-6198) long text, undo True, width `78` → `Rebuild the invoicing export pipeline for the regional offices acros… · u undo` (cells `78`, ends ` · u undo`)
examples: (TC-6199) long no-undo text, undo False, width `194` → `Undone — Rebuild the invoicing export pipeline for the regional offices across every warehouse, subsidiary and distribution centre before the external audit begins in December and the quarterly…` (cells `194`)
examples: (TC-6199) long no-undo text, undo False, width `192` → `Undone — Rebuild the invoicing export pipeline for the regional offices across every warehouse, subsidiary and distribution centre before the external audit begins in December and the quarter…` (cells `192`)
examples: (TC-6199) long no-undo text, undo False, width `116` → `Undone — Rebuild the invoicing export pipeline for the regional offices across every warehouse, subsidiary and dist…` (cells `116`)
examples: (TC-6199) long no-undo text, undo False, width `78` → `Undone — Rebuild the invoicing export pipeline for the regional offices acros…` (cells `78`)
examples: (TC-6201) wide text `重新设计发票导出流水线并覆盖所有区域办公室和子公司的审计准备工作 done · kept on the gantt`, undo True, width `78` → `重新设计发票导出流水线并覆盖所有区域办公室和子公司的审计准备工作 don… · u undo` (`78` cells, `46` codepoints, no half glyph)
examples: (TC-6201) wide text, undo True, width `116` → `重新设计发票导出流水线并覆盖所有区域办公室和子公司的审计准备工作 done · kept on the gantt · u undo` (`98` cells, one row)
examples: (TC-6202) markup text `[b]Fix[/b] [@click=app.quit]now[/]`, undo True, width `116` → `[b]Fix[/b] [@click=app.quit]now[/] · u undo` (`43` cells, brackets literal, no MarkupError, only ink/mut spans)
examples: (TC-6204) raw `Fix\r\nbug\x07\tnow`, undo False, width `116` → clean `Fix bug now`, line `Fix bug now`; `a\tb` and `a\nb` each → `a b`; no control byte, one row
examples: (TC-6184) short line spans → outcome `#e6edf3`, suffix `#8b98a5`, no span holds `#2dd4bf`, `#f43f5e` or `#fbbf24` (examples.json `colors`)
examples: (TC-6215) wide line at width `78` → `views.vis` `78`, cell before ` · u undo` is `…`; control example line `Fix bug now` holds no control byte

StatusLine
req: HLR-5671, HLR-5672, HLR-5673, HLR-5675, HLR-5676, HLR-5679, LLR-5671.1, LLR-5671.2, LLR-5671.3, LLR-5671.4, LLR-5672.1, LLR-5672.2, LLR-5672.3, LLR-5673.1, LLR-5675.4, LLR-5675.5, LLR-5676.2, LLR-5679.1
in: id; classes
out: StatusLine widget
func: NEW: one-row `Static` whose constructor takes only `id`/`classes` (no text value), with `DEFAULT_CSS` height 1, `padding: 0 1` and the `#0b0f17` statusbar background; keeps the stored outcome `(text, undo)` and paints it through `format_outcome` at `self.content_size.width or max(0, self.size.width - 2)` on mount and resize (blank while nothing is set); has no bindings and its `update` receives a Rich `Text`, so the markup census holds without an EXEMPT row
module: taskboard/ribbon.py
examples: (TC-6182) content width at screen widths 196, 194, 118, 80 → `194`, `192`, `116`, `78` cells (examples.json `widths.*.content`)
examples: (TC-6183) launch at 194×29 with no outcome → plain text empty, content height `1`, viewport `26` rows (`statusbar.viewport_rows_after`)
examples: (TC-6181) at 194×29 and 118×30 → statusbar height `3` (`statusbar.height_after`), `#ribbon` row 0, `#statusline` row 1, `#keybar` row 2
examples: (TC-6203) markup census over `taskboard/` → no unsafe sink/parser site, the StatusLine update site is safe with no EXEMPT row
examples: (TC-6214) the status line has no bindings; key bar primary/more at content width `116` equal examples.json `keybar.primary`/`keybar.more`
examples: (TC-6219) start-up `Links migrated` outcome painted at the real content width after mount/resize (not blank / bare suffix); `format_outcome(..., width <= 0)` is blank

StatusLine.show
req: HLR-5672, HLR-5673, LLR-5672.1, LLR-5672.2, LLR-5672.3, LLR-5672.4, LLR-5673.1, LLR-5675.1, LLR-5675.2, LLR-5675.3
in: StatusLine self; str text; bool undo = True
out: None
func: NEW: stores `(text, undo)` replacing any previous outcome and paints through `format_outcome` at the current content width; never posts a toast and sets no timer, so the outcome stays until the next show, a clear, a press of `u` or a board switch
module: taskboard/ribbon.py
examples: (TC-6186) show `Build component library done · kept on the gantt`, undo True, content width `116` → `Build component library done · kept on the gantt · u undo`, one outcome
examples: (TC-6187) show `Undone — Write the migration guide is back as it was.`, undo False, content width `116` → `Undone — Write the migration guide is back as it was.`, no `u undo`
examples: (TC-6188) show `A` then `B` at content width `116` → the line equals `B`'s expected line, `A` absent, one outcome
examples: (TC-6189) show at content width `116` → the app's toast list gains no entry and the status line holds the outcome
examples: (TC-6190) outcome shown, cursor moved, view `4` selected and more than `10` s of ticks → plain text unchanged each time

StatusLine.clear
req: HLR-5673, HLR-5678, LLR-5671.3, LLR-5673.2, LLR-5673.3, LLR-5678.2, LLR-5678.3
in: StatusLine self
out: None
func: NEW: clears the stored outcome and paints the blank status line, keeping its height-1 row in the statusbar
module: taskboard/ribbon.py
examples: (TC-6183) clear at 194×29 → plain text empty, content height `1`, viewport `26` rows
examples: (TC-6191) after a board switch → blank; switching back to the first board → still blank
examples: (TC-6192) after `u` over a cascade entry → blank; after `u` with an empty stack → blank
examples: (TC-6212) after a `+` cascade outcome then `u` → status line blank
examples: (TC-6213) with an empty stack, `u` → status line blank while `Nothing to undo.` is a notice

StatusLine.on_resize
req: HLR-5675, LLR-5675.4
in: StatusLine self; object event
out: None
func: NEW: repaints the stored outcome through `format_outcome` at the new content width without a new outcome being set; `on_mount` uses the same repaint
module: taskboard/ribbon.py
examples: (TC-6200) long outcome shown at 196 columns then resized to 80 → `Rebuild the invoicing export pipeline for the regional offices acros… · u undo` (cells `78`); resized to 118 → `Rebuild the invoicing export pipeline for the regional offices across every warehouse, subsidiary and dist… · u undo` (cells `116`)
examples: (AT-5675) status line content height `1` at every width and on resize

TaskboardApp.CSS
req: HLR-5671, LLR-5671.1, LLR-5671.3
in: none
out: str css
func: NEW: inline class variable `#statusbar { height: 3; }` loaded after `CSS_PATH` (`taskboard.tcss`), growing the statusbar from 2 to 3 rows — ribbon row 0, status line row 1, key bar row 2 — and leaving 26 viewport rows at 194×29
module: taskboard/app.py
examples: (TC-6181) `#statusbar` height after → `3` (before `2`), viewport rows at 194×29 → `26` (before `27`) (examples.json `statusbar`)

TaskboardApp.compose
req: HLR-5671, LLR-5671.1, LLR-5671.2, LLR-5671.5, LLR-5679.1
in: TaskboardApp self
out: ComposeResult
func: CHANGED: yields `Ribbon(id="ribbon")`, then the new `StatusLine(id="statusline")`, then `KeyBar(id="keybar")` inside `#statusbar`; the ribbon clock and key bar rows stay as on the post-incS1 tree (incS1's `d`/`w`/`W` rows and `del` delete show) and incS3 adds no binding, `KEYMAP` row or key bar text change for any view
module: taskboard/app.py
examples: (TC-6181) app at 194×29 → `#statusbar` 3 rows, `ribbon.y < statusline.y`, `statusline.y == ribbon.y + 1`, `keybar.y == statusline.y + 1`
examples: (TC-6185) at 118 columns with `ribbon.datetime` frozen at 2026-12-11 12:34:56 (UTC 18:34:56) → clock plain ` 12:34:56 · Fri 11 Dec 2026 · W50 · Mexico City 12:34 · New York 13:34 ` (`71` cells), key bar primary equals `? Map  ; More  q Quit  B Boards  1 Lanes  2 Agenda  3 Gantt  4  5  6  7  8  9  0  ↵  a  e  del  d  L  O  ⇥  H  ↓  ↑` and more equals `?  ;  q  B  1  2  3  4  5  6  7  8  9  0  ↵  a  e  del  d  L  x  X  v  u  t  T  O  M  [  ]  !  b  +  -  w  W  m +6` (post-incS1 tree, examples.json `keybar`)
examples: (TC-6214) `app_bindings()` equals examples.json `bindings` (post-incS1 key set), the status line has no bindings, key bar primary/more at width `116` equal examples.json `keybar.primary`/`keybar.more`

TaskboardApp.say_outcome
req: HLR-5672, HLR-5673, HLR-5674, HLR-5678, HLR-5679, LLR-5672.1, LLR-5672.2, LLR-5672.3, LLR-5672.4, LLR-5674.1, LLR-5674.2, LLR-5674.3, LLR-5674.4, LLR-5678.1, LLR-5678.3, LLR-5679.1
in: TaskboardApp self; str text; bool undo = True
out: None
func: NEW: the one I-S3-1 seat: finds `#statusline` if mounted and calls `show(text, undo)`, replacing the previous outcome; never calls `notify`; every warning or error, every refusal/no-op even at information severity, every capture-view text and every unlisted informational notice stays on `notify` and leaves the status line untouched
module: taskboard/app.py
examples: (TC-6186) `say_outcome("Build component library done · kept on the gantt")` at 118 columns → `Build component library done · kept on the gantt · u undo`, no Toast
examples: (TC-6187) `say_outcome("Undone — Write the migration guide is back as it was.", undo=False)` at 118 columns → `Undone — Write the migration guide is back as it was.`, no `u undo`
examples: (TC-6188) `say_outcome(A)` then `say_outcome(B)` at 118 columns → line equals `B`'s expected line, `A` absent
examples: (TC-6189) `say_outcome(...)` at 118 columns → no new Toast in the toast list, status line holds the outcome
examples: (TC-6193) warning refusal (archiving a task with an open dependent) and failed-write error → both Toasts with shipped text, status line plain text unchanged
examples: (TC-6194) `Nothing to undo.`, `m re-applies the last date move — nothing to re-apply` and `nothing to remove — the selection waits on no task` → each a Toast with its shipped text, status line unchanged
examples: (TC-6195) capture dump `Dumped → <project> · <board>   ·   alt+u undo`, append `Added to <task> · <project> — <N> lines, <K> links · alt+u undo`, undo `Undone: …` → each a Toast, main status line unchanged
examples: (TC-6196) outcome shown then a `Ready` notice and a warning refusal raised → both Toasts, status line plain text byte-identical before and after
examples: (AT-5673) outcome shown, cursor/view moves and more than `10` s of ticks pass → status line plain text unchanged

TaskboardApp._clear_outcome
req: HLR-5673, HLR-5678, LLR-5673.2, LLR-5673.3, LLR-5678.2, LLR-5678.3
in: TaskboardApp self
out: None
func: NEW: finds `#statusline` if mounted and calls `clear()`, used by `switch_board` and by the undo clears
module: taskboard/app.py
examples: (TC-6191) outcome on board A, switch to board B → blank; switch back to A → still blank
examples: (TC-6192) `u` over a cascade entry or with an empty stack → blank line
examples: (TC-6212) `+` outcome shown then `u` → blank line, no new Toast
examples: (TC-6213) empty stack `u` → blank line and `Nothing to undo.` notice

TaskboardApp.switch_board
req: HLR-5673, LLR-5673.2
in: TaskboardApp self; str bid
out: None
func: CHANGED: remembers the stored `(text, undo)` and clears the status line outcome through `_clear_outcome()` when switching to another board, before the new board's own start outcomes; when `_open_board()` returns False (link-migration error) restores the prior outcome unchanged through `StatusLine.show(text, undo)` on the rollback path
module: taskboard/app.py
examples: (TC-6191) outcome on board A, switch to board B → status line blank; switch back to board A → still blank
examples: (TC-6217) outcome on board A, switch to board B whose link migration fails → board A returns with the status line unchanged (same outcome and suffix)

TaskboardApp._on_offer_answered
req: HLR-5677, HLR-5674, LLR-5677.5, LLR-5677.6, LLR-5674.1, LLR-5674.4
in: TaskboardApp self; list? chosen
out: None
func: CHANGED: replaces the conversion `notify` at 3247 with `say_outcome(f"Milestones: {n} converted{late} · backup {result.backup}", undo=True)`; keeps the error notice, the `0 converted` notice and the `Not now` notice as notices; no `Milestones` toast for a conversion
module: taskboard/app.py
examples: (TC-6209) 2 converted, 1 no longer eligible → status line `Milestones: 2 converted · 1 no longer eligible · backup board.json.pre-milestones · u undo`, no Toast
examples: (TC-6194) 0 converted, 1 ineligible → `Milestones: 0 converted · 1 no longer eligible` stays a Toast, status line unchanged
examples: (TC-6193) offer error → error Toast, status line unchanged; `Not now — this offer won't show again; M makes any task a milestone.` stays an information Toast

TaskboardApp._migrate_links
req: HLR-5677, HLR-5674, LLR-5677.5, LLR-5677.6, LLR-5674.1
in: TaskboardApp self; bool at_switch = False
out: bool ok
func: CHANGED: replaces the migration `notify` at 3286 with `say_outcome(f"Links migrated: {n} task{'s' if n != 1 else ''} · backup {result.backup}", undo=True)`; keeps the at-switch error notice and the exit error message
module: taskboard/app.py
examples: (TC-6209) 6 changed tasks → status line `Links migrated: 6 tasks · backup board.json.pre-links-migration · u undo`, no Toast
examples: (TC-6209) 1 changed task → status line `Links migrated: 1 task · backup board.json.pre-links-migration · u undo`, no Toast
examples: (TC-6193) migration error → error notice stays a Toast, status line unchanged

TaskboardApp.action_phase_move
req: HLR-5677, LLR-5677.2, LLR-5677.6
in: TaskboardApp self; int delta
out: None
func: CHANGED: replaces the `counted in the ✓ rail` `notify` at 4037 with `say_outcome(f"{task.title} done · counted in the ✓ rail", undo=True)`; the gantt done path still calls `_notify_folded`
module: taskboard/app.py
examples: (TC-6206) `]` on grouped kanban finishing `Build component library` and leaving the nav → status line `Build component library done · counted in the ✓ rail · u undo`, no Toast

TaskboardApp._notify_folded
req: HLR-5677, LLR-5677.2, LLR-5677.6
in: TaskboardApp self; Task task
out: None
func: CHANGED: replaces the reached `notify` at 4072 and the kept-on-the-gantt `notify` at 4075 with `say_outcome(..., undo=True)` using the shipped text before the suffix; no notice for either outcome
module: taskboard/app.py
examples: (TC-6206) reached milestone `Rate limiting` → status line `Rate limiting reached · ◇✓ · u undo`, no Toast
examples: (TC-6210) task `Build component library` kept on the gantt → status line `Build component library done · kept on the gantt · u undo`, no Toast

TaskboardApp.action_milestone_toggle
req: HLR-5677, HLR-5674, LLR-5677.3, LLR-5677.6, LLR-5674.1
in: TaskboardApp self
out: None
func: CHANGED: replaces the `notify` at 4106 and 4113 with `say_outcome(..., undo=True)` (`<clip40> is a task again`, `<clip40> is a milestone · <glyph> <Mon D><moved><late> · <where>`); keeps the no-date refusal warning notice at 4099
module: taskboard/app.py
examples: (TC-6207) clearing milestone `Rate limiting` → status line `Rate limiting is a task again · u undo`, no Toast
examples: (TC-6207) setting milestone `Rate limiting` with due 2026-12-11 → status line `Rate limiting is a milestone · ◆ Dec 11 · shown on the gantt · u undo`, no Toast
examples: (TC-6207) setting milestone with start 2026-12-09 and due 2026-12-11 → status line `Rate limiting is a milestone · ◆ Dec 11 · start was Dec 9 · shown on the gantt · u undo`, no Toast
examples: (TC-6207) setting milestone with start 2026-12-01 and late due 2026-12-03 → status line `Rate limiting is a milestone · ◆ Dec 3 · start was Dec 1 · ▲8d · shown on the gantt · u undo`, no Toast
examples: (TC-6193) no-date refusal → warning Toast, status line unchanged

TaskboardApp.link_tasks
req: HLR-5677, HLR-5674, LLR-5677.4, LLR-5677.6, LLR-5674.1
in: TaskboardApp self; Task waiter; Task pred
out: bool ok
func: CHANGED: replaces the `notify` at 4217 with `say_outcome(f"{clip(waiter.title, 40)} waits on {clip(pred.title, 40)}", undo=True)`; keeps the refusal warning notice
module: taskboard/app.py
examples: (TC-6208) `Launch new homepage` waits on `Crash reporting` → status line `Launch new homepage waits on Crash reporting · u undo`, no Toast
examples: (TC-6193) refusal (self, closed task or loop) → warning Toast, status line unchanged

TaskboardApp.unlink_tasks
req: HLR-5677, LLR-5677.4, LLR-5677.6
in: TaskboardApp self; Task waiter; Task pred
out: None
func: CHANGED: replaces the `notify` at 4229 with `say_outcome(f"{clip(waiter.title, 40)} no longer waits on {clip(pred.title, 40)}", undo=True)`
module: taskboard/app.py
examples: (TC-6208) removing `Launch new homepage` waiting on `Crash reporting` → status line `Launch new homepage no longer waits on Crash reporting · u undo`, no Toast

TaskboardApp._cascade_toast
req: HLR-5677, LLR-5677.1, LLR-604.2, LLR-5015.5
in: TaskboardApp self; Task task; object plan; int sd = 0
out: str text
func: CHANGED: drops the `u undo` segment from the keys tail; keeps the ladder's lead, cascade clause, project-slip and ends segments and the trailing `m change for this move` / `m change` / empty key; measures the ladder against the status-line outcome room (screen width - 11 = content width - 9) rather than the screen width so a rung degrades before `format_outcome` cuts; returns plain text for `say_outcome` to append ` · u undo` after the `m` key
module: taskboard/app.py
examples: (TC-6205) solo `+` on `Build component library` → `▌Build component library due Dec 11 (+1 wd) · ends Dec 10 → Dec 11 · m change for this move` (examples.json `outcomes.cascade.text`; shipped was `▌Build component library due Dec 11 (+1 wd) · ends Dec 10 → Dec 11 · u undo · m change for this move`)
examples: (TC-6205) the same text through the suffix at 118 columns → `▌Build component library due Dec 11 (+1 wd) · ends Dec 10 → Dec 11 · m change for this move · u undo` (examples.json `outcomes.cascade.line`)
examples: (TC-6218) two-cell-band cascade at 118 columns → `▌TTTTTTTTTTTTTTTTT due Dec 11 (+1 wd) · pushed DDDDDDDDDDDDDDDDDDDDDDDDD +1 wd each · m change · u undo` (`103` cells; the old rung `117` cells would be cut mid-word)
examples: (TC-6218) two-cell-band cascade at 80 columns → `▌TTTTTTTTTTT… due Dec 11 (+1 wd) · pushed 1 +1 wd each · m change · u undo` (`74` cells; the old rung `79` cells would be cut mid-word)

TaskboardApp._outcome
req: HLR-5672, LLR-5672.5
in: TaskboardApp self; str text; bool undo = True
out: None
func: CHANGED (post-incS1, R-E3-3): replaces incS1's `_outcome` body with `self.say_outcome(text, undo)`; the message arrives WITHOUT ` · u undo` and `undo=True` lets `say_outcome` append exactly one suffix; strip clear/direct/`w` outcomes no longer post a Toast
module: taskboard/app.py
examples: (TC-6216) strip clear message `▌Send invoice due cleared (was Dec 30)`, undo True at 118 → status line `▌Send invoice due cleared (was Dec 30) · u undo` (one suffix), no Toast; direct `▌Write notes due Dec 11` and a `w` message same
examples: (TC-6211, E3-S3-7) incS2 quick-add created confirmation `Undone — <title> left the board.` with undo=False → status line `Undone — <title> left the board.`, no `u undo`, no Toast

TaskboardApp._apply_cascade
req: HLR-5677, LLR-5677.1, LLR-5677.6, LLR-5674.4
in: TaskboardApp self; Task task; int sd; int dd; str? mode = None; bool say_solo = True
out: None
func: CHANGED: replaces `self.notify(self._cascade_toast(...), title="Move", markup=False)` at 4507 with the outcome through `_outcome` (incS1's seat, whose body is `say_outcome` in unit 20) with `undo=True` — on the batch base this is `self.say_outcome(self._cascade_toast(...), undo=True)`; no `Move` toast exists for the outcome, other notices such as `Ready` stay notices
module: taskboard/app.py
examples: (TC-6205) solo `+` at 118 columns → status line `▌Build component library due Dec 11 (+1 wd) · ends Dec 10 → Dec 11 · m change for this move · u undo`, no `Move` Toast
examples: (TC-6196) a `Ready` notice raised after the outcome → Toast with its shipped text, status line byte-identical

TaskboardApp.action_undo
req: HLR-5678, HLR-5673, HLR-5674, LLR-5678.1, LLR-5678.2, LLR-5678.3, LLR-5673.3, LLR-5674.2
in: TaskboardApp self
out: None
func: CHANGED: replaces the `notify` at 4621, 4634, 4660 and 4675 with `say_outcome(..., undo=False)` (no suffix); clears the status line on the silent cascade branch; clears the line and keeps `Nothing to undo.` as an information notice at 4681; no `Undo` toast exists for the four confirmations
module: taskboard/app.py
examples: (TC-6211) undo single-task entry `Write the migration guide` → status line `Undone — Write the migration guide is back as it was.` (no `u undo`), no `Undo` Toast
examples: (TC-6211) undo milestone-conversion entry → status line `Milestone conversion undone — the tasks are back as they were`
examples: (TC-6211) undo link-migration entry → status line `Links migration undone — the old links now read as waits.`
examples: (TC-6211) undo template-insert entry of 2 tasks → status line `Template insert undone — 2 tasks removed`
examples: (TC-6211, E3-S3-7) undo the incS2 quick-add creation entry → status line `Undone — <title> left the board.` (no `u undo`, no `Undo` Toast; arrives through the swapped `_outcome` seat)
examples: (TC-6212) undo a cascade entry → status line blank, dates restored, no new Toast
examples: (TC-6213) empty undo stack → status line blank while `Nothing to undo.` is a Toast
examples: (TC-6192) outcome shown then `u` over a single-task entry → `Undone — Write the migration guide is back as it was.` with no suffix; over a cascade → blank; empty stack → blank plus notice
examples: (TC-6194) `u` with empty stack, `m` with nothing to re-apply (`m re-applies the last date move — nothing to re-apply`) and `x` on the chain map with no incoming link (`nothing to remove — the selection waits on no task`) → each a Toast, status line unchanged

## Entities

[Data: StatusLine.outcome]
in: tuple[str, bool]
desc: the one outcome the status line holds — text and the undo flag; replaced by `StatusLine.show`, cleared by `StatusLine.clear`, read by the mount/resize repaint; blank paints the reserved row
sequence:
  show: StatusLine.show wins → format_outcome
  clear: StatusLine.clear wins → format_outcome
  resize: StatusLine.on_resize → format_outcome

[Interface: statusline]
desc: `StatusLine(id="statusline")` between `Ribbon` and `KeyBar` inside `#statusbar`; read-only, height 1, `padding: 0 1`, no bindings; constructor takes only `id`/`classes`

[Interface: statusbar]
desc: `Vertical(id="statusbar")` docked bottom, height 3 via `TaskboardApp.CSS` (loaded after `taskboard.tcss`), background `#0b0f17`; `#ribbon` row 0, `#statusline` row 1, `#keybar` row 2 — supersedes the baseline height-2 description (E3-S3-14)

## Edges

StatusLine ──▶ [Data: StatusLine.outcome]
StatusLine.show ──▶ [Data: StatusLine.outcome]
StatusLine.show ──▶ format_outcome
StatusLine.clear ──▶ [Data: StatusLine.outcome]
StatusLine.clear ──▶ format_outcome
StatusLine.on_resize ──▶ [Data: StatusLine.outcome]
StatusLine.on_resize ──▶ format_outcome
format_outcome ──▶ [Data: StatusLine.outcome]
format_outcome ──▶ models.strip_controls
format_outcome ──▶ views.vis
format_outcome ──▶ views.clip
TaskboardApp.compose ──▶ [Interface: statusline]
TaskboardApp.compose ──▶ StatusLine
TaskboardApp.say_outcome ──▶ StatusLine.show
TaskboardApp._clear_outcome ──▶ StatusLine.clear
TaskboardApp.switch_board ──▶ TaskboardApp._clear_outcome
TaskboardApp.switch_board ──▶ StatusLine.show
TaskboardApp.action_undo ──▶ TaskboardApp.say_outcome
TaskboardApp.action_undo ──▶ TaskboardApp._clear_outcome
TaskboardApp._on_offer_answered ──▶ TaskboardApp.say_outcome
TaskboardApp._migrate_links ──▶ TaskboardApp.say_outcome
TaskboardApp.action_phase_move ──▶ TaskboardApp.say_outcome
TaskboardApp._notify_folded ──▶ TaskboardApp.say_outcome
TaskboardApp.action_milestone_toggle ──▶ TaskboardApp.say_outcome
TaskboardApp.link_tasks ──▶ TaskboardApp.say_outcome
TaskboardApp.unlink_tasks ──▶ TaskboardApp.say_outcome
TaskboardApp._apply_cascade ──▶ TaskboardApp._outcome
TaskboardApp._outcome ──▶ TaskboardApp.say_outcome
TaskboardApp._apply_cascade ──▶ TaskboardApp._cascade_toast
TaskboardApp._cascade_toast ──▶ views.vis
TaskboardApp._apply_cascade ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp._on_offer_answered ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp._migrate_links ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp.action_milestone_toggle ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp.link_tasks ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp.unlink_tasks ──▶ [Data: TaskboardApp._undo_stack]
[Data: TaskboardApp._undo_stack] ──▶ TaskboardApp.action_undo

 ## Requirement coverage

> HLR-5671 → ribbon.format_outcome, StatusLine, TaskboardApp.CSS, TaskboardApp.compose
> HLR-5672 → StatusLine, StatusLine.show, TaskboardApp.say_outcome, TaskboardApp._outcome
> HLR-5673 → StatusLine.show, StatusLine.clear, TaskboardApp._clear_outcome, TaskboardApp.switch_board, TaskboardApp.action_undo
> HLR-5674 → TaskboardApp.say_outcome, TaskboardApp._on_offer_answered, TaskboardApp._migrate_links, TaskboardApp.action_milestone_toggle, TaskboardApp.link_tasks, TaskboardApp.action_undo, TaskboardApp._apply_cascade
> HLR-5675 → ribbon.format_outcome, StatusLine, StatusLine.on_resize
> HLR-5676 → ribbon.format_outcome, StatusLine
> HLR-5677 → TaskboardApp._cascade_toast, TaskboardApp._apply_cascade, TaskboardApp.action_phase_move, TaskboardApp._notify_folded, TaskboardApp.action_milestone_toggle, TaskboardApp.link_tasks, TaskboardApp.unlink_tasks, TaskboardApp._on_offer_answered, TaskboardApp._migrate_links
> HLR-5678 → TaskboardApp.action_undo, TaskboardApp._clear_outcome, TaskboardApp.say_outcome
> HLR-5679 → ribbon.format_outcome, StatusLine, TaskboardApp.compose, TaskboardApp.say_outcome
> LLR-5671.1 → StatusLine, TaskboardApp.CSS, TaskboardApp.compose
> LLR-5671.2 → StatusLine, TaskboardApp.compose
> LLR-5671.3 → StatusLine, StatusLine.clear, TaskboardApp.CSS
> LLR-5671.4 → ribbon.format_outcome, StatusLine
> LLR-5671.5 → TaskboardApp.compose
> LLR-5672.1 → TaskboardApp.say_outcome, StatusLine.show, ribbon.format_outcome
> LLR-5672.2 → TaskboardApp.say_outcome, StatusLine.show, ribbon.format_outcome
> LLR-5672.3 → TaskboardApp.say_outcome, StatusLine.show
> LLR-5672.4 → TaskboardApp.say_outcome, StatusLine.show
> LLR-5672.5 → TaskboardApp._outcome, TaskboardApp.say_outcome, StatusLine.show
> LLR-5673.1 → StatusLine.show, StatusLine
> LLR-5673.2 → TaskboardApp.switch_board, TaskboardApp._clear_outcome, StatusLine.clear
> LLR-5673.3 → TaskboardApp.action_undo, TaskboardApp._clear_outcome, TaskboardApp.say_outcome
> LLR-5674.1 → TaskboardApp.say_outcome, TaskboardApp._on_offer_answered, TaskboardApp._migrate_links, TaskboardApp.action_milestone_toggle, TaskboardApp.link_tasks
> LLR-5674.2 → TaskboardApp.say_outcome, TaskboardApp.action_undo
> LLR-5674.3 → TaskboardApp.say_outcome
> LLR-5674.4 → TaskboardApp.say_outcome, TaskboardApp._on_offer_answered, TaskboardApp._apply_cascade
> LLR-5675.1 → ribbon.format_outcome, StatusLine.show
> LLR-5675.2 → ribbon.format_outcome, StatusLine.show
> LLR-5675.3 → ribbon.format_outcome, StatusLine.show
> LLR-5675.4 → StatusLine.on_resize, StatusLine.show
> LLR-5675.5 → ribbon.format_outcome, StatusLine
> LLR-5676.1 → ribbon.format_outcome
> LLR-5676.2 → ribbon.format_outcome, StatusLine
> LLR-5676.3 → ribbon.format_outcome
> LLR-5677.1 → TaskboardApp._cascade_toast, TaskboardApp._apply_cascade
> LLR-5677.2 → TaskboardApp.action_phase_move, TaskboardApp._notify_folded
> LLR-5677.3 → TaskboardApp.action_milestone_toggle
> LLR-5677.4 → TaskboardApp.link_tasks, TaskboardApp.unlink_tasks
> LLR-5677.5 → TaskboardApp._on_offer_answered, TaskboardApp._migrate_links
> LLR-5677.6 → TaskboardApp._apply_cascade, TaskboardApp.action_phase_move, TaskboardApp._notify_folded, TaskboardApp.action_milestone_toggle, TaskboardApp.link_tasks, TaskboardApp.unlink_tasks, TaskboardApp._on_offer_answered, TaskboardApp._migrate_links
> LLR-5678.1 → TaskboardApp.action_undo, TaskboardApp.say_outcome
> LLR-5678.2 → TaskboardApp.action_undo, TaskboardApp._clear_outcome
> LLR-5678.3 → TaskboardApp.action_undo, TaskboardApp._clear_outcome, TaskboardApp.say_outcome
> LLR-5679.1 → TaskboardApp.compose, StatusLine, TaskboardApp.say_outcome
> LLR-5679.2 → ribbon.format_outcome, StatusLine
