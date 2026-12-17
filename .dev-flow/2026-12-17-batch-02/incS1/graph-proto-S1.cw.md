# Code-Wire prototype — incS1 (strip.py, app.py, keymap.py, models.py) — the when strip and the week shift

Only the differences from `graph-baseline-S1.cw.md`: new `strip.py` (`Echo`, `WhenPlan`,
`STRIP_MAX_CHARS`, `clean_line`, `parse_when`, `echo_due`, `WhenStripInput`, `WhenStrip`), the
`d`/`w`/`W` key seat rows and the delete row without the `d` alias, the `apply_plan` FIXED 7
start write, and the app's seat, callbacks, commit and outcome seat. TODAY is Friday 2026-12-11
(`examples.json today`), and every computed date, echo, moved map, cut and toast below is a
value of `incS1/examples/examples.json`. The rulings applied are R-E1-1 (Q1–Q9 accepted),
R-E1-2 / R-E2-1 (`STRIP_MAX_CHARS = 200`, one `clean_line`: CR/LF/CRLF read as one space,
`models.strip_controls`, whitespace collapse, outer strip, cap), R-E3-2 (cleaning in the input
subclass `WhenStripInput` on typed text, bracketed paste and `ctrl+v`) and R-E3-3 (`_outcome`
receives a message without ` · u undo` and appends it when `undo` is true); the interface names
and shapes are I-S1-1 and I-S3-1.

> The baseline seats `plan_move`, `resolve_mode`, `project_end`, `snapshot`, `restore`,
> `parse_iso`, `_md`, `read_date_word`, `refusal_notice`, `clip`, `action_delete`,
> `action_due_bump`, `_snapshot`, `action_undo`, `selected_task` and `_cascade_toast` are
> reused unchanged; `_apply_cascade` keeps its cascade work and only routes its outcome
> through the new `_outcome` seat. `strip.py` is new.

## Nodes

Echo
req: HLR-5654, LLR-5654.1, LLR-5654.4, LLR-5655.1, LLR-5655.2, LLR-5655.3
in: str text; bool ok; object? plan
out: Echo echo
func: NEW (I-S1-1): the preview value of one strip text — `text` what the strip echo line paints, `ok` true exactly when Enter commits a change (cascade, direct set or clear), `plan` then the `WhenPlan` commit payload, else `ok` false and `plan` None
module: taskboard/strip.py
examples: (TC-6113) due_fri preview → text `due of Design system: Dec 10 → Dec 18 (+6 wd) · pushes Build portal pages, QA, Launch · ends Dec 24 → Dec 31 · ↵ sets it`, ok True, plan not None
examples: (TC-6116) due_clear preview → text `due of Send invoice: Dec 30 → none · pushes nothing · ends Dec 30 → no due · ↵ clears it`, ok True, plan kind clear
examples: (TC-6109) refused preview → text `Not a date: due "blob" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`, ok False, plan None

WhenPlan
req: HLR-5655, LLR-5655.1, LLR-5655.2, LLR-5655.3
in: str kind; str field; str? target_iso; int sd; int dd; str? old_iso
out: WhenPlan plan
func: NEW dataclass (E3-S1-7): the commit payload in `Echo.plan` — `kind` `"cascade" | "set" | "clear"`, `field` `"due" | "start"`, `target_iso` resolved ISO date or None (clear), `sd`/`dd` the stored cascade deltas (0 for set/clear), `old_iso` the pre-commit stored date or None; `echo_due` computes it with the same `today`/base rule as the preview; `_commit_when` dispatches on `kind` and passes the payload's `sd`/`dd` to `_apply_cascade`
module: taskboard/strip.py
examples: (TC-6119) `echo.due_fri.plan` → kind cascade, field due, target_iso `2026-12-18`, sd `0`, dd `8`, old_iso `2026-12-10`; (TC-6120) `echo.direct_due_today.plan` → kind set, field due, target_iso `2026-12-11`, sd `0`, dd `0`, old_iso None; (TC-6121) `echo.due_clear.plan` → kind clear, field due, target_iso None, sd `0`, dd `0`, old_iso `2026-12-30`

clean_line
req: HLR-5657, LLR-5657.1, LLR-5657.2, LLR-5657.3, LLR-5657.4
in: str raw
out: str text
func: NEW (I-S1-1 + R-E1-2 / R-E2-1, one rule shared by every strip kind): replace every CR, LF or CRLF with one space, apply `models.strip_controls`, collapse every whitespace run (tab included) to one space, strip outer whitespace, then cut to `STRIP_MAX_CHARS` (200); non-ASCII printable characters stay as typed so the parser refuses them
module: taskboard/strip.py
examples: (TC-6127) raw 250 `x` characters → text 200 `x` characters (hostile.long.raw_len `250` → hostile.long.cleaned_len `200`)
examples: (TC-6128) raw `fri\x07` → `fri`; raw `fri\t` → `fri` (hostile.control.cleaned, hostile.control_tab.cleaned)
examples: (TC-6129) raw `fri\r\njunk` → `fri junk`; raw `fri\njunk` → `fri junk`; raw `fri\rjunk` → `fri junk` (hostile.crlf/lf/cr.cleaned)
examples: (TC-6130) raw `mañana` → `mañana` (cleaned unchanged; echo then refuses it)
examples: (TC-6107) raw `start fri` → `start fri` (outer spaces already stripped)

parse_when
req: HLR-5653, LLR-5653.2, LLR-5653.3, LLR-5653.7, LLR-5657.3
in: str raw
out: tuple(str kind, str field, str word)
func: NEW: calls `clean_line(raw)` then trims outer whitespace; empty → `("empty", "due", "")`; leading whitespace word `start` (any case) with non-empty rest → `("date" or "clear", "start", rest)`; otherwise the due field holds the whole trimmed text; `none` (any case) is kind `clear`, never a date word; a bare `start` stays a due date word `start`
module: taskboard/strip.py
examples: (TC-6107) raw `fri` → kind `date`, field `due`, word `fri`; raw `start fri` → kind `date`, field `start`, word `fri`; raw `START fri` → field `start`, word `fri`; raw `start  jan 11` → field `start`, word `jan 11`; raw `start` → kind `date`, field `due`, word `start`
examples: (TC-6108) raw `none` → kind `clear`, field `due`, word `none`; raw `None` → same; raw `start none` → kind `clear`, field `start`, word `none`; raw `clear` → kind `date`, field `due`, word `clear`
examples: (TC-6112) raw `` → kind `empty`, field `due`, word ``; raw `2026-12-10` → kind `date`, field `due`, word `2026-12-10`
examples: (TC-6129) raw `fri\r\njunk` → kind `date`, field `due`, word `fri junk`

echo_due
req: HLR-5653, HLR-5654, HLR-5657, HLR-5658, LLR-5653.1, LLR-5653.2, LLR-5653.3, LLR-5653.4, LLR-5653.5, LLR-5653.6, LLR-5653.7, LLR-5654.1, LLR-5654.2, LLR-5654.3, LLR-5654.4, LLR-5654.5, LLR-5657.4, LLR-5657.5, LLR-5658.1
in: Board board; Task? task_or_none; str text; date today
out: Echo echo
func: NEW (I-S1-1): pure preview for the selected task (empty Echo when task_or_none is None): parse_when(text); immediately after parse_when (before empty/clear/date handling) refuses any `start` field on a milestone with the milestone text and ok False (so `start none` cannot clear a milestone's start); reads dates ONLY through `dates.read_date_word` (never passes `none`), builds refusals ONLY with `dates.refusal_notice`, plans ONLY with `plan_move`/`resolve_mode`/`project_end`/`parse_iso`/`_md`; ordering refusal skipped for a milestone and applies to due words only on a non-milestone; emits change/clear/empty/unchanged/ordering/milestone texts with push and ends clauses; ok true only for cascade/set/clear and plan is then a `WhenPlan` computed with the same today/base rule; never writes the board, projects or board file
module: taskboard/strip.py
examples: (TC-6106) today `2026-12-11`: `fri` reads `2026-12-18` (`Dec 18`); `+3d` → `2026-12-14` (`Dec 14`); `+2w` → `2026-12-25` (`Dec 25`); `jan 11` → `2027-01-11` (`Jan 11`); `eom` → `2026-12-31` (`Dec 31`); `today` → `2026-12-11` (`Dec 11`); `tomorrow` → `2026-12-12` (`Dec 12`); `2026-12-18` → `2026-12-18` (`Dec 18`); `friday` → `2026-12-18` (`Dec 18`); `dec 25` → `2026-12-25` (`Dec 25`); `none` never sent to read_date_word
examples: (TC-6107) Design system + `fri` → echo text `due of Design system: Dec 10 → Dec 18 (+6 wd) · pushes Build portal pages, QA, Launch · ends Dec 24 → Dec 31 · ↵ sets it`, ok True; Outline the work + `start fri` → `start of Outline the work: Dec 9 → Dec 18 (+7 wd) · pushes nothing · ↵ sets it`, ok True; Design system + `start` → `Not a date: due "start" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`, ok False
examples: (TC-6108) Send invoice + `none` → `due of Send invoice: Dec 30 → none · pushes nothing · ends Dec 30 → no due · ↵ clears it`, ok True; Design system + `start none` → `start of Design system: Dec 8 → none · pushes nothing · ↵ clears it`, ok True; Design system + `clear` → `Not a date: due "clear" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`, ok False
examples: (TC-6109) Design system + `blob` → `Not a date: due "blob" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`, ok False; Design system + `start blob` → `Not a date: start "blob" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`, ok False
examples: (TC-6110) Design system + `2026-12-01` → `due Dec 1 is before the start of Design system (Dec 8) · ↵ does nothing`, ok False; Design system + `start 2026-12-30` → `start Dec 30 is after the due of Design system (Dec 10) · ↵ does nothing`, ok False
examples: (TC-6111) Launch (milestone) + `start fri` → `A milestone has one date, its due — type the date word alone`, ok False; Launch (milestone) + `start none` → the same `echo.milestone_start_none.text`, ok False (no clear)
examples: (TC-6112) Design system + `` → `due of Design system · now Dec 10 · type a date word, none clears it, or start <date word> sets the start`, ok False; Design system + `2026-12-10` → `due of Design system: Dec 10 (unchanged) · ↵ keeps it`, ok False; Write notes + `none` → `due of Write notes: none (unchanged) · ↵ keeps it`, ok False
examples: (TC-6113) Design system + `+3d` → `due of Design system: Dec 10 → Dec 14 (+2 wd) · pushes Build portal pages, QA, Launch · ends Dec 24 → Dec 25 · ↵ sets it`, ok True; Write notes + `today` → `due of Write notes: none → Dec 11 (+0 wd) · pushes nothing · ↵ sets it`, ok True (plan kind set); Write notes + `start today` → `start of Write notes: none → Dec 11 (+0 wd) · pushes nothing · ↵ sets it`, ok True (plan kind set)
examples: (TC-6114) Design system + `fri` → push clause ` · pushes Build portal pages, QA, Launch`; Lead of many + `fri` → `due of Lead of many: Dec 10 → Dec 18 (+6 wd) · pushes Dependent 1, Dependent 2, Dependent 3 and 1 more · ends Dec 18 → Dec 25 · ↵ sets it`; Outline the work + `start fri` → ` · pushes nothing`
examples: (TC-6115) Design system + `fri` → ` · ends Dec 24 → Dec 31`; Send invoice + `none` → ` · ends Dec 30 → no due`; Outline the work + `start fri` → no ` · ends ` clause; Write notes + `today` → `due of Write notes: none → Dec 11 (+0 wd) · pushes nothing · ↵ sets it` with no ` · ends ` clause
examples: (TC-6116) Design system + `start none` → `start of Design system: Dec 8 → none · pushes nothing · ↵ clears it`, ok True, plan kind clear
examples: (TC-6117) Design system + `fri` → board snapshot (tasks, projects, settings) identical before and after, echo text `due of Design system: Dec 10 → Dec 18 (+6 wd) · pushes Build portal pages, QA, Launch · ends Dec 24 → Dec 31 · ↵ sets it`; same identity for `start fri` and `none`
examples: (TC-6127) Design system + 250 `x` chars → `Not a date: due — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`, ok False
examples: (TC-6128) Design system + `fri\x07` → `due of Design system: Dec 10 → Dec 18 (+6 wd) · pushes Build portal pages, QA, Launch · ends Dec 24 → Dec 31 · ↵ sets it`; same for `fri\t`
examples: (TC-6129) Design system + `fri\r\njunk` → `Not a date: due "fri junk" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`, ok False (`hostile.crlf.echo.text`); same for `fri\njunk` and `fri\rjunk`
examples: (TC-6130) Design system + `mañana` → `Not a date: due "mañana" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`, ok False
examples: (TC-6131) Design system + `+9999d` → `Not a date: due "+9999d" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`, ok False
examples: (TC-6132) Write notes (start None, due None) + `start fri` → `start of Write notes: none → Dec 18 (+5 wd) · pushes nothing · ↵ sets it`, ok True, plan kind cascade with moved t-solo `2026-12-18`, `None` (echo.start_on_empty.moved)
examples: (TC-6118) long-title task + `fri` → echo text `due of A very long task title that will make the echo line wider than the screen so it gets cut with an ellipsis: Dec 10 → Dec 18 (+6 wd) · pushes nothing · ends Dec 10 → Dec 18 · ↵ sets it`, ok True (width cut is WhenStrip.on_resize)

WhenStripInput
req: HLR-5657, HLR-5659, LLR-5652.1, LLR-5657.1, LLR-5657.2, LLR-5657.3, LLR-5659.1
in: str raw
out: str value
func: NEW: the shared one-line Input subclass of the strip (R-E3-2): cleaning lives here — overrides `on_paste` for Textual `events.Paste` and applies the same rule to typed text and `ctrl+v` (`action_paste`), inserting `clean_line(raw)` (CR/LF/CRLF → one space, controls removed, whitespace runs collapsed, outer stripped, at most `STRIP_MAX_CHARS`); printable `d`, `w`, `W` are inserted as text and no main-screen action fires; cursor stays at the end of the inserted text; extends as the base for incS2's kind `add` (overridable paste/hint/bindings hooks)
module: taskboard/strip.py
examples: (TC-6127) paste 250 `x` → value 200 `x` characters (hostile.long.cleaned_len `200`)
examples: (TC-6128) type `fri\x07` → value `fri`; type `fri\t` → value `fri`
examples: (TC-6129) paste `fri\r\njunk` → value `fri junk`; paste `fri\njunk` → `fri junk`; paste `fri\rjunk` → `fri junk`
examples: (TC-6130) type `mañana` → value `mañana` (echo shows the refusal)
examples: (TC-6133) strip focused, press `d`, then `w`, then `W` → value `dwW`; selection and task dates unchanged, no board action

WhenStrip
req: HLR-5652, HLR-5654, HLR-5659, LLR-5652.1, LLR-5652.3, LLR-5654.6, LLR-5657.4, LLR-5659.1, LLR-5659.2, LLR-5659.3, LLR-5659.5
in: TaskboardApp app; Task task
out: WhenStrip strip
func: NEW (I-S1-1): one docked one-line strip widget (the `WhenStripInput` subclass plus a one-row echo `Static` with height 1, `no_wrap`, no horizontal padding, fed only a markup-inert Rich `Text(Echo.text)`) mounted on demand between `#viewport` and `#statusbar`, never a ModalScreen and never yielded by compose; opened empty and focused with cursor at end; at most one strip; priority `escape` cancels unchanged; `tab`/`shift+tab` are consumed no-op on the strip so focus cannot leave it (incS2 will bind `tab` to the form); `Input.Changed` fires the echo callback; `Input.Submitted` (including `ctrl+m`) fires the submit callback; no board writes while typing
module: taskboard/strip.py
examples: (TC-6103) `d` on selected Design system at 118×30 → one focused `Input` value `""`, echo line `due of Design system · now Dec 10 · type a date word, none clears it, or start <date word> sets the start`, strip docked above `#statusbar`, board still rendered, no `ModalScreen`; second `d` inserts `d` into the input
examples: (TC-6105) `d` + `fri` + `esc` → strip closed, text cleared, focus back on `#board`, dates and board bytes unchanged, no undo entry; same after typing `none`
examples: (TC-6130) `d` + `mañana` → echo line `Not a date: due "mañana" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`, ok False
examples: (TC-6134) gantt and kanban with strip focused + `esc` → strip closes, no `Focus off`/focus-exit effect, focus state unchanged, board unchanged
examples: (TC-6135) `d` + `fri` + `enter` → Input.Submitted commits (moved map echo.due_fri.moved) and opens no `TaskDetails`; the same with `ctrl+m`
examples: (TC-6137) gantt/agenda/chainmap strip focused + `tab` then `shift+tab` → focus stays on the strip `Input`, strip still mounted, board unchanged; `escape` then closes the strip

WhenStrip.on_resize
req: HLR-5654, LLR-5654.6
in: WhenStrip self
out: None
func: NEW: on resize recomputes the echo line cut to the strip's actual content width (screen width minus padding; no horizontal padding) with the `views.set_cell_size` rule (last cell `…` when wider) and repaints the one-row markup-inert `Static` from Rich `Text(Echo.text)`, through the same echo callback; board untouched
module: taskboard/strip.py
examples: (TC-6118) long echo text at width `118` → cut `due of A very long task title that will make the echo line wider than the screen so it gets cut with an ellipsis: Dec…` (echo.long_cut_118.cut)
examples: (TC-6118) long echo text at width `80` → cut `due of A very long task title that will make the echo line wider than the scree…` (echo.long_cut_80.cut)

TaskboardApp.compose
req: HLR-5652, LLR-5652.1, LLR-5652.3
in: TaskboardApp self
out: ComposeResult widgets
func: UNCHANGED: yields `#viewport` with BoardView `#board`, then Vertical `#statusbar` with Ribbon `#ribbon` and KeyBar `#keybar`; yields NO strip widget (action_due mounts the one WhenStrip on demand between `#viewport` and `#statusbar`, and `_close_when_strip` removes it), never a modal
module: taskboard/app.py
examples: (TC-6103) main screen at 118×30 before `d` → tree holds `#viewport` and `#statusbar` with no WhenStrip and no `ModalScreen`; after `d` on Design system the tree adds one WhenStrip with one `Input` between them
examples: (TC-6105) after `esc` → WhenStrip gone, `#viewport` and `#statusbar` unchanged

TaskboardApp.check_action
req: HLR-5659, LLR-5652.3, LLR-5659.1, LLR-5659.2, LLR-5659.3, LLR-5659.4, LLR-5659.5
in: TaskboardApp self; str action; tuple[object, ...] parameters
out: bool? allowed
func: CHANGED: while a WhenStrip is mounted, returns False for every SEAT_ACTIONS action, the view's focus/arrow/tab bindings, and Textual focus traversal (`focus_next`, `focus_previous`) so Tab/Shift+Tab cannot move focus off the strip and the strip's own priority escape, Input submit/printable keys are the only keys; no board action or focus move fires behind the strip; with no strip the shipped guards stand and `delete` still reaches action_delete
module: taskboard/app.py
examples: (TC-6133) strip focused, action `due`, `week_later` or `week_earlier` → allowed False; pressing `d`, `w`, `W` appends to the input and leaves selection and dates unchanged
examples: (TC-6134) strip focused, action `focus_exit` or `escape` → allowed False so the strip's cancel closes it, no focus-exit effect on gantt or kanban
examples: (TC-6135) strip focused, action `details` → allowed False, `enter`/`ctrl+m` reaches the Input submit and opens no TaskDetails
examples: (TC-6136) main screen with no strip, action `delete` → allowed True; `d` reaches `action_due` (strip) and never the delete confirmation
examples: (TC-6137) strip focused on gantt/agenda/chainmap, action `focus_next` or `focus_previous` → allowed False; Tab/Shift+Tab keeps focus on the strip Input and Escape still closes it

TaskboardApp.action_due
req: HLR-5651, HLR-5652, LLR-5651.2, LLR-5652.1, LLR-5652.2, LLR-5653.7
in: TaskboardApp self
out: None
func: NEW: `d` action in the six task views: with no selected task returns opening nothing, writing nothing and showing no outcome; otherwise mounts the one WhenStrip between `#viewport` and `#statusbar` for `self.selected_task`, empty/focused at end, sets the strip's current task id and paints the empty echo from `echo_due(self.board, task, "", date.today())`
module: taskboard/app.py
examples: (TC-6103) selected Design system + `d` → one empty focused strip above `#statusbar`, echo line `due of Design system · now Dec 10 · type a date word, none clears it, or start <date word> sets the start`, no modal; second `d` is typed into the input
examples: (TC-6104) no selection (`selected_task_id` None on a board with tasks, and on an empty board) + `d` → no strip mounted, board file bytes identical, no outcome
examples: (TC-6102) `KEYMAP` row `d` action `due` in swimlanes/agenda/gantt/kanban/focus/chainmap shows `d Due` in the key bar; no other view shows it

TaskboardApp._on_when_changed
req: HLR-5653, HLR-5654, HLR-5659, LLR-5653.2, LLR-5653.3, LLR-5653.4, LLR-5653.5, LLR-5653.6, LLR-5653.7, LLR-5654.1, LLR-5654.2, LLR-5654.3, LLR-5654.4, LLR-5654.5, LLR-5659.1
in: TaskboardApp self; str text
out: None
func: NEW: `Input.Changed` callback: resolves the strip's current task and calls `strip.echo_due(self.board, task, text, date.today())`, stores the Echo on the strip and paints `Echo.text` as a markup-inert Rich `Text` in the one-row echo line cut to the strip's actual content width; performs no board, project or file write
module: taskboard/app.py
examples: (TC-6113) Design system + `fri` → echo line `due of Design system: Dec 10 → Dec 18 (+6 wd) · pushes Build portal pages, QA, Launch · ends Dec 24 → Dec 31 · ↵ sets it`; `+3d` → `due of Design system: Dec 10 → Dec 14 (+2 wd) · pushes Build portal pages, QA, Launch · ends Dec 24 → Dec 25 · ↵ sets it`
examples: (TC-6116) Send invoice + `none` → echo line `due of Send invoice: Dec 30 → none · pushes nothing · ends Dec 30 → no due · ↵ clears it`
examples: (TC-6117) Design system + type `fri` then `start fri` → board file bytes identical before and after; echo texts as echo.due_fri.text and echo.start_fri.text
examples: (TC-6109) Design system + `blob` → echo line `Not a date: due "blob" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`
examples: (TC-6111) milestone Launch + `start fri` → echo line `A milestone has one date, its due — type the date word alone`
examples: (TC-6133) strip focused + press `d`, `w`, `W` → text becomes `dwW`, echo updates through this callback, no board action

TaskboardApp._on_when_submitted
req: HLR-5655, HLR-5659, LLR-5655.1, LLR-5655.2, LLR-5655.3, LLR-5655.4, LLR-5655.5, LLR-5659.3
in: TaskboardApp self; str text
out: None
func: NEW: `Input.Submitted` callback (also `ctrl+m`): computes/reads the Echo; when `ok` is True calls `_commit_when` and closes the strip; when `ok` is False and it is a refusal (parser, ordering, milestone) keeps the strip open and focused with no write and no outcome; when `ok` is False and it is empty/unchanged/clear-absent closes the strip unchanged with no board file write and no undo entry; never opens `TaskDetails`
module: taskboard/app.py
examples: (TC-6119) Design system + `fri` + Enter → moves equal echo.due_fri.moved, outcome `▌Desig… due Dec 18 (+6 wd) · pushed 3 +5 wd each · Client +9 wd past ◆ · ends Dec 24 → Dec 31 · m · u undo` (toasts.due_fri_118, title Move), strip closed, undo stack +1; Outline the work + `start fri` + Enter → echo.start_fri.moved, outcome `▌Outline the work starts Dec 18 (+7 wd) · m change for this move · u undo` (toasts.start_fri_118)
examples: (TC-6120) Write notes + `today` + Enter → due stored `2026-12-11`, outcome `▌Write notes due Dec 11 · u undo`, one undo restores None; `start today` → start `2026-12-11`, outcome `▌Write notes starts Dec 11 · u undo`
examples: (TC-6121) Send invoice + `none` + Enter → due None, start unchanged, outcome `▌Send invoice due cleared (was Dec 30) · u undo`; Design system + `start none` → start None, due unchanged, outcome `▌Design system start cleared (was Dec 8) · u undo`
examples: (TC-6122) empty Enter, same-date Enter (`2026-12-10` on Design system) and `none` on Write notes → each closes the strip, board file byte-identical, undo stack unchanged
examples: (TC-6123) `blob`, `start blob`, the due-before-start word and `start fri` on a milestone, each followed by Enter → strip still mounted and focused, board file byte-identical, no outcome notice
examples: (TC-6135) strip focused + `enter` or `ctrl+m` with `fri` → commits the date and opens no `TaskDetails`

TaskboardApp._on_when_cancelled
req: HLR-5652, HLR-5659, LLR-5652.3, LLR-5659.2
in: TaskboardApp self
out: None
func: NEW: priority `escape` callback while the strip has focus: closes the strip through `_close_when_strip`, clears its text, returns focus to `#board`, leaves the selected task, its dates, the board file and the undo stack unchanged, and never runs the view's `focus_exit`
module: taskboard/app.py
examples: (TC-6105) Design system + `d`, type `fri`, `esc` → strip gone, focus back on `#board`, dates `2026-12-08`/`2026-12-10` as before, board file bytes unchanged, no undo entry; same after typing `none`
examples: (TC-6134) gantt and kanban with strip open and focused + `esc` → strip closed, no `Focus off`/focus-exit effect, focus state unchanged, board file bytes unchanged

TaskboardApp._close_when_strip
req: HLR-5652, LLR-5652.1, LLR-5652.3
in: TaskboardApp self
out: None
func: NEW: the one close seat: when a WhenStrip is mounted removes it, clears its text and current task id, drops the one-strip guard and returns focus to `#board`; is a no-op when no strip is mounted
module: taskboard/app.py
examples: (TC-6103) strip open on Design system → close → strip absent from the tree, its text cleared, focus on `#board`; a second close → no change
examples: (TC-6105) cancel after `fri` → close leaves the task dates and board file bytes unchanged

TaskboardApp._commit_when
req: HLR-5655, HLR-5658, LLR-5655.1, LLR-5655.2, LLR-5655.3, LLR-5658.1
in: TaskboardApp self; Task task; Echo echo
out: None
func: NEW: dispatches on the `WhenPlan` payload in an `ok` Echo: `kind` cascade calls `_apply_cascade(task, plan.sd, plan.dd)` (the one cascade seat; no direct write); a direct zero-delta set (`kind` set, `today` on an absent field) takes `snap = self._snapshot(task)` BEFORE mutating `start_date`/`due_date`, writes that one field from `plan.field`/`plan.target_iso`, appends `snap` as ONE undo entry, saves, refreshes and sends the suffix-less direct outcome through `_outcome(..., title="When")`; a clear (`kind` clear) likewise snapshots BEFORE mutating, writes that field None, appends `snap`, saves, refreshes and sends the clear outcome through `_outcome(..., title="When")`; the other date and other tasks stay untouched
module: taskboard/app.py
examples: (TC-6119) Design system + `fri` cascade echo (plan kind cascade, sd `0`, dd `8`) → calls `_apply_cascade(task, 0, 8)`, moved map echo.due_fri.moved, outcome `▌Desig… due Dec 18 (+6 wd) · pushed 3 +5 wd each · Client +9 wd past ◆ · ends Dec 24 → Dec 31 · m · u undo`, one undo restores all; Outline the work + `start fri` → moved map echo.start_fri.moved, outcome `▌Outline the work starts Dec 18 (+7 wd) · m change for this move · u undo`
examples: (TC-6120) Write notes + `today` (plan kind set) → pre-mutation snapshot holds start/due both None, due stored `2026-12-11`, no other task moves, outcome `▌Write notes due Dec 11 · u undo`, one undo restores `None`; `start today` → start stored `2026-12-11`, outcome `▌Write notes starts Dec 11 · u undo`
examples: (TC-6121) Send invoice + `none` (plan kind clear) → pre-mutation snapshot holds due `2026-12-30`, due None, start unchanged, outcome `▌Send invoice due cleared (was Dec 30) · u undo`, one undo restores due `2026-12-30`; Design system + `start none` → start None, due unchanged, outcome `▌Design system start cleared (was Dec 8) · u undo`
examples: (TC-6132) Write notes (no start) + `start fri` → cascade sd `7`, dd `0`, apply_plan writes start `2026-12-18` with due `None` (echo.start_on_empty.moved), one undo restores start None

TaskboardApp._apply_cascade
req: HLR-5655, HLR-5656, LLR-5655.1, LLR-5656.1, LLR-5656.2
in: TaskboardApp self; Task task; int sd; int dd; str? mode = None; bool say_solo = True
out: None
func: CHANGED: keeps the one cascade seat (plan_move against resolved mode, snapshot, apply_plan, ONE cascade undo entry, save_atomic when more than one task moves else save, refresh_view) but the move outcome goes through the one `_outcome` seat as a suffix-less message (the shipped `_cascade_toast` text with its ` · u undo` segment removed) with title `Move`, so `_outcome` appends ` · u undo`; `say_solo` still keeps the editor silent unless others move or flag adds overlaps
module: taskboard/app.py
examples: (TC-6119) Design system sd `0`, dd `8` at width 118 → moved echo.due_fri.moved, outcome `▌Desig… due Dec 18 (+6 wd) · pushed 3 +5 wd each · Client +9 wd past ◆ · ends Dec 24 → Dec 31 · m · u undo`, one undo restores every moved date; Outline the work sd `9`, dd `0` → moved echo.start_fri.moved, outcome `▌Outline the work starts Dec 18 (+7 wd) · m change for this move · u undo`
examples: (TC-6124) Design system sd `7`, dd `7` → moved week.week_later.moved, outcome `▌Desig… due Dec 17 (+5 wd) · pushed 3 +4 wd each · Client +8 wd past ◆ · ends Dec 24 → Dec 30 · m · u undo`
examples: (TC-6125) Design system sd `-7`, dd `-7` → moved week.week_earlier.moved, outcome `▌Design system due Dec 3 (-5 wd) · m change for this move · u undo`

TaskboardApp._outcome
req: HLR-5655, HLR-5656, LLR-5655.1, LLR-5655.2, LLR-5655.3, LLR-5656.1, LLR-5656.2, LLR-5656.3
in: TaskboardApp self; str text; bool undo = True; str title = "Move"
out: None
func: NEW (I-S3-1 / R-E3-3): the one outcome seat for strip and w/W outcomes; receives a message WITHOUT ` · u undo` and appends ` · u undo` exactly when `undo` is True; today calls `self.notify(message, title=title, markup=False)` at the single call site where incS3 will call `say_outcome(text, undo=undo)` (replacing this body; incS3 ignores the toast title); cascade move outcomes use title `Move` (shipped Move toast tests unchanged), clear/direct-set outcomes use title `When`; refusals and warnings never use it (they call `notify` with `severity="warning"`, `markup=False`)
module: taskboard/app.py
examples: (TC-6119) outcome text `▌Desig… due Dec 18 (+6 wd) · pushed 3 +5 wd each · Client +9 wd past ◆ · ends Dec 24 → Dec 31 · m · u undo` (base `▌Desig… due Dec 18 (+6 wd) · pushed 3 +5 wd each · Client +9 wd past ◆ · ends Dec 24 → Dec 31 · m` plus ` · u undo`) → one notify with that exact message, title Move, markup False; `▌Outline the work starts Dec 18 (+7 wd) · m change for this move · u undo` same seat
examples: (TC-6120) outcome text `▌Write notes due Dec 11 · u undo` (base `▌Write notes due Dec 11`) → one notify title When, markup False
examples: (TC-6121) outcome text `▌Send invoice due cleared (was Dec 30) · u undo` (base `▌Send invoice due cleared (was Dec 30)`) → one notify title When, markup False
examples: (TC-6124) outcome text `▌Desig… due Dec 17 (+5 wd) · pushed 3 +4 wd each · Client +8 wd past ◆ · ends Dec 24 → Dec 30 · m · u undo` → one notify title Move, markup False
examples: (TC-6126) refusal text `A week shift needs a task with dates.` → warning notice outside this seat, severity warning, markup False

TaskboardApp.action_week_later
req: HLR-5651, HLR-5656, HLR-5659, LLR-5651.2, LLR-5656.1, LLR-5656.3, LLR-5659.1
in: TaskboardApp self
out: None
func: NEW: `w` in the six task views on a selected task with at least one readable start/due: computes sd `7` when start readable else `0`, dd `7` when due readable else `0` (milestone ignores sd; no date invented for an absent field) and calls `_apply_cascade(task, sd, dd)`; with no selection or no readable date changes nothing, writes no board file, pushes no undo entry and shows `A week shift needs a task with dates.` as a warning notice with markup off
module: taskboard/app.py
examples: (TC-6124) Design system (`2026-12-08`, `2026-12-10`) + `w` → sd `7`, dd `7`, moved t-design `2026-12-15`/`2026-12-17`, t-build `2026-12-18`/`2026-12-24`, t-qa `2026-12-25`/`2026-12-29`, t-launch `2026-12-30`/`2026-12-30`, outcome `▌Desig… due Dec 17 (+5 wd) · pushed 3 +4 wd each · Client +8 wd past ◆ · ends Dec 24 → Dec 30 · m · u undo`; Review the work (due-only) + `w` → sd `0`, dd `7`, moved t-dueonly start `None` due `2026-12-25`, outcome `▌Review the work due Dec 25 (+5 wd) · Client +5 wd past ◆ · ends Dec 24 → Dec 25 · m change for this move · u undo`; Outline the work (start-only) + `w` → sd `7`, dd `0`, moved t-startonly start `2026-12-16` due `None`, outcome `▌Outline the work starts Dec 16 (+5 wd) · m change for this move · u undo`; Launch (milestone) + `w` → sd `7`, dd `7`, moved t-launch `2026-12-31`/`2026-12-31`, outcome `▌Launch due Dec 31 (+5 wd) · Client A portal +9 wd past ◆ · ends Dec 24 → Dec 31 · m change for this move · u undo`
examples: (TC-6126) no selection + `w`, or undated Write notes + `w` → warning notice text `A week shift needs a task with dates.`, board file bytes identical, no undo entry
examples: (TC-6102) `KEYMAP` row `w` action `week_later` shows `w` in the six task views and in no other view

TaskboardApp.action_week_earlier
req: HLR-5651, HLR-5656, HLR-5659, LLR-5651.2, LLR-5656.2, LLR-5656.3, LLR-5659.1
in: TaskboardApp self
out: None
func: NEW: `W` in the six task views on a selected task with at least one readable date: moves each readable date seven calendar days earlier (sd `-7` / dd `-7` for present fields; milestone ignores sd) through `_apply_cascade(task, sd, dd)`; with no selection or no readable date changes nothing, writes no board file, pushes no undo entry and shows the same warning notice
module: taskboard/app.py
examples: (TC-6125) Design system + `W` → sd `-7`, dd `-7`, moved week.week_earlier.moved (`2026-12-01`, `2026-12-03`), outcome `week.week_earlier.toast_118`, one undo restores prior dates
examples: (TC-6126) undated Write notes + `W` → warning notice `A week shift needs a task with dates.`, board file bytes identical, no undo entry
examples: (TC-6102) `KEYMAP` row `W` action `week_earlier` shows `W` in the six task views and in no other view

TaskboardApp.refresh_view
req: HLR-5654, LLR-5654.6
in: TaskboardApp self
out: None
func: CHANGED: on repaint, after the board render, if a WhenStrip is open re-invokes its echo callback so the echo line is recomputed and cut to the new screen width with the `…` rule; board rendering stays otherwise byte-identical and nothing is written
module: taskboard/app.py
examples: (TC-6118) strip open with the long-title echo at width `118` → echo line equals `due of A very long task title that will make the echo line wider than the screen so it gets cut with an ellipsis: Dec…` (echo.long_cut_118.cut)
examples: (TC-6118) the same at width `80` → echo line equals `due of A very long task title that will make the echo line wider than the screen so it gets cut with the scree…` (echo.long_cut_80.cut)

apply_plan
req: HLR-5658, LLR-5658.1
in: Board board; Plan plan
out: None
func: CHANGED (FIXED 7): guard `if t.start_date is not None and s:` becomes `if s:` so a planned start is written onto a task whose stored `start_date` is None; the due write `if d:` and vanished-task skip stay, and every other field stays untouched
module: taskboard/models.py
examples: (TC-6132) `fixed7` board (Solo start `None`, due `2026-12-18`), plan start `2026-12-18` and due `2026-12-18` → applied start_date `2026-12-18`, due_date `2026-12-18` (fixed7.fixed_expected); the old rule would leave start None (fixed7.base_applied.start_date)
examples: (TC-6132) plan.moved includes a task id no longer on the board → that task is skipped, other fields unchanged

KEYMAP
req: HLR-5651, HLR-5659, LLR-5651.1, LLR-5651.2, LLR-5656.1, LLR-5656.2, LLR-5656.3, LLR-5659.1, LLR-5659.4
in: none
out: tuple[Key, ...] rows
func: CHANGED: the delete row becomes `Key("delete", "del", "delete", "Del", primary=True, group="task")` with no `d` alias; adds `Key("d", "d", "due", "Due", primary=True, group="task", views=(six task views))` and the `w`/`W` rows `Key("w", "w", "week_later", "Week later", group="date", views=six)` and `Key("W", "W", "week_earlier", "Week earlier", group="date", views=six)`; generated BINDINGS and the key bar follow the one seat
module: taskboard/keymap.py
examples: (TC-6101) raw `KEYMAP` → one delete row keys `delete`, show `del`, action `delete`, label `Del`, primary True, group `task`; no delete alias on `d`; `delete` opens `Delete 'Design system'?` while `d` opens the strip
examples: (TC-6102) raw `KEYMAP` → `d` show `d` action `due` label `Due` primary True group `task`, `w` show `w` action `week_later` label `Week later` group `date`, `W` show `W` action `week_earlier` label `Week earlier` group `date`, all `views` = `("swimlanes", "agenda", "gantt", "kanban", "focus", "chainmap")`; `fit_bar(400, view)` shows `d Due`, `w`, `W` in those six and in no other view (`setup`, `flow` show none)
examples: (TC-6136) selected Design system on main screen → `delete` runs action_delete and opens `Delete 'Design system'?`, `d` runs action_due and opens the strip with no confirmation

## Entities

[Data: strip.STRIP_MAX_CHARS]
in: int
desc: 200 characters, the one cap shared by every strip kind (I-S1-1 / R-E1-2); clean_line and WhenStripInput cut to it

[Data: TaskboardApp._when_strip]
in: WhenStrip?
desc: the one open WhenStrip widget or None; at most one at a time; read by check_action/refresh_view and written by action_due/_close_when_strip (mounted on demand, never yielded by compose)

[Data: TaskboardApp._when_task_id]
in: str?
desc: id of the selected task the strip was opened for; read by the echo/submit callbacks, cleared on close

[Data: WhenStrip.echo]
in: Echo?
desc: the last Echo painted in the strip echo line, produced by strip.echo_due and read by resize/submit
sequence:
  typeText: TaskboardApp._on_when_changed → strip.echo_due wins → WhenStrip.on_resize
  resize: TaskboardApp._on_when_changed → WhenStrip.on_resize wins

[Data: App.focused]
in: Widget?
desc: the focused widget; action_due focuses the strip Input, _close_when_strip and _on_when_cancelled return focus to #board

[Data: App.screen_stack]
in: list[Screen]
desc: main screen stack; opening/closing the when strip adds no ModalScreen

[Interface: key seat]
desc: the keys generated from KEYMAP for the main screen and the six task views
offers: (TC-6101) "delete" → TaskboardApp.action_delete
offers: (TC-6102) "d" → TaskboardApp.action_due
offers: (TC-6102) "w" → TaskboardApp.action_week_later
offers: (TC-6102) "W" → TaskboardApp.action_week_earlier

[I/O: board file]
desc: the open board's board.json; written only on a commit (cascade, direct set or clear) and undo, and byte-identical on echo, esc, refusal and no-change Enter

## Edges

[Outside: key delete] ──▶ TaskboardApp.action_delete
when: main screen, task selected, no WhenStrip open
[Outside: key d] ──▶ TaskboardApp.action_due
when: main screen, six task views, no WhenStrip open
[Outside: key w] ──▶ TaskboardApp.action_week_later
when: main screen, six task views, no WhenStrip open
[Outside: key W] ──▶ TaskboardApp.action_week_earlier
when: main screen, six task views, no WhenStrip open
[Outside: key escape] ──▶ TaskboardApp._on_when_cancelled
when: WhenStrip Input focused
[Outside: key enter] ──▶ TaskboardApp._on_when_submitted
when: WhenStrip Input focused (also ctrl+m)
KEYMAP ──▶ [Interface: key seat]
TaskboardApp.check_action ──▶ [Data: TaskboardApp._when_strip]
TaskboardApp.check_action ──▶ [Data: App.focused]
TaskboardApp.action_due ──▶ TaskboardApp.selected_task
TaskboardApp.action_due ──▶ WhenStrip
TaskboardApp.action_due ──▶ echo_due
TaskboardApp.action_due ──▶ [Data: TaskboardApp._when_strip]
TaskboardApp.action_due ──▶ [Data: TaskboardApp._when_task_id]
WhenStrip ──▶ WhenStripInput
WhenStrip ──▶ TaskboardApp._on_when_changed
WhenStrip ──▶ TaskboardApp._on_when_submitted
WhenStrip ──▶ TaskboardApp._on_when_cancelled
WhenStrip ──▶ [Data: WhenStrip.echo]
WhenStrip ──▶ [Data: App.focused]
WhenStrip.on_resize ──▶ TaskboardApp._on_when_changed
WhenStripInput ──▶ clean_line
WhenStripInput ──▶ [Data: strip.STRIP_MAX_CHARS]
clean_line ──▶ [Data: strip.STRIP_MAX_CHARS]
parse_when ──▶ clean_line
echo_due ──▶ parse_when
echo_due ──▶ read_date_word
echo_due ──▶ refusal_notice
echo_due ──▶ plan_move
echo_due ──▶ resolve_mode
echo_due ──▶ project_end
echo_due ──▶ parse_iso
echo_due ──▶ _md
echo_due ──▶ WhenPlan
TaskboardApp._on_when_changed ──▶ echo_due
TaskboardApp._on_when_changed ──▶ [Data: TaskboardApp._when_task_id]
TaskboardApp._on_when_changed ──▶ [Data: WhenStrip.echo]
TaskboardApp._on_when_submitted ──▶ echo_due
TaskboardApp._on_when_submitted ──▶ TaskboardApp._commit_when
TaskboardApp._on_when_submitted ──▶ TaskboardApp._close_when_strip
TaskboardApp._on_when_cancelled ──▶ TaskboardApp._close_when_strip
TaskboardApp._close_when_strip ──▶ [Data: TaskboardApp._when_strip]
TaskboardApp._close_when_strip ──▶ [Data: TaskboardApp._when_task_id]
TaskboardApp._close_when_strip ──▶ [Data: App.focused]
TaskboardApp._commit_when ──▶ TaskboardApp._apply_cascade
TaskboardApp._commit_when ──▶ TaskboardApp._snapshot
TaskboardApp._commit_when ──▶ TaskboardApp._outcome
TaskboardApp._commit_when ──▶ [I/O: board file]
TaskboardApp._commit_when ──▶ WhenPlan
TaskboardApp._apply_cascade ──▶ TaskboardApp._outcome
TaskboardApp._apply_cascade ──▶ apply_plan
TaskboardApp._apply_cascade ──▶ [I/O: board file]
TaskboardApp.action_week_later ──▶ TaskboardApp.selected_task
TaskboardApp.action_week_later ──▶ TaskboardApp._apply_cascade
TaskboardApp.action_week_earlier ──▶ TaskboardApp.selected_task
TaskboardApp.action_week_earlier ──▶ TaskboardApp._apply_cascade
TaskboardApp.refresh_view ──▶ [Data: TaskboardApp._when_strip]
TaskboardApp.refresh_view ──▶ TaskboardApp._on_when_changed

> ## Proposed interface changes
> None: R-E2-1 keeps I-S1-1's one shared `clean_line` (CR/LF/CRLF read as one space,
> `models.strip_controls`, whitespace collapse, outer strip, `STRIP_MAX_CHARS = 200`); the
> slice table now uses `clean_line`, `STRIP_MAX_CHARS` and `strip_max_chars`, and the interface
> names and shapes (`Echo`, `echo_due`, `WhenPlan`) stand as pinned in I-S1-1.

> ## Requirement coverage
> HLR-5651 → KEYMAP, TaskboardApp.action_due, TaskboardApp.action_week_later, TaskboardApp.action_week_earlier
> HLR-5652 → WhenStrip, TaskboardApp.compose, TaskboardApp.action_due, TaskboardApp._on_when_cancelled, TaskboardApp._close_when_strip
> HLR-5653 → parse_when, echo_due, TaskboardApp._on_when_changed
> HLR-5654 → Echo, echo_due, TaskboardApp._on_when_changed, WhenStrip.on_resize, TaskboardApp.refresh_view
> HLR-5655 → TaskboardApp._on_when_submitted, TaskboardApp._commit_when, TaskboardApp._apply_cascade, TaskboardApp._outcome, WhenPlan
> HLR-5656 → TaskboardApp.action_week_later, TaskboardApp.action_week_earlier, TaskboardApp._apply_cascade, TaskboardApp._outcome
> HLR-5657 → clean_line, echo_due, WhenStripInput
> HLR-5658 → echo_due, TaskboardApp._commit_when, apply_plan
> HLR-5659 → KEYMAP, WhenStripInput, WhenStrip, TaskboardApp.check_action, TaskboardApp._on_when_cancelled, TaskboardApp._on_when_submitted
> LLR-5651.1 → KEYMAP, baseline app_bindings, baseline action_delete
> LLR-5651.2 → KEYMAP, TaskboardApp.action_due, TaskboardApp.action_week_later, TaskboardApp.action_week_earlier
> LLR-5652.1 → TaskboardApp.compose, TaskboardApp.action_due, WhenStrip, TaskboardApp._close_when_strip
> LLR-5652.2 → TaskboardApp.action_due, baseline selected_task
> LLR-5652.3 → WhenStrip, TaskboardApp.compose, TaskboardApp._on_when_cancelled, TaskboardApp._close_when_strip, TaskboardApp.check_action
> LLR-5653.1 → echo_due, baseline read_date_word
> LLR-5653.2 → parse_when, echo_due, TaskboardApp._on_when_changed
> LLR-5653.3 → parse_when, echo_due
> LLR-5653.4 → echo_due, baseline refusal_notice
> LLR-5653.5 → echo_due
> LLR-5653.6 → echo_due, TaskboardApp._on_when_changed
> LLR-5653.7 → parse_when, echo_due, TaskboardApp.action_due
> LLR-5654.1 → Echo, echo_due, TaskboardApp._on_when_changed
> LLR-5654.2 → echo_due
> LLR-5654.3 → echo_due, baseline project_end
> LLR-5654.4 → Echo, echo_due, TaskboardApp._on_when_changed
> LLR-5654.5 → echo_due, TaskboardApp._on_when_changed
> LLR-5654.6 → WhenStrip, WhenStrip.on_resize, TaskboardApp.refresh_view
> LLR-5655.1 → TaskboardApp._on_when_submitted, TaskboardApp._commit_when, TaskboardApp._apply_cascade, TaskboardApp._outcome, Echo, WhenPlan
> LLR-5655.2 → TaskboardApp._on_when_submitted, TaskboardApp._commit_when, TaskboardApp._outcome, Echo, WhenPlan
> LLR-5655.3 → TaskboardApp._on_when_submitted, TaskboardApp._commit_when, TaskboardApp._outcome, Echo, WhenPlan
> LLR-5655.4 → TaskboardApp._on_when_submitted
> LLR-5655.5 → TaskboardApp._on_when_submitted
> LLR-5656.1 → TaskboardApp.action_week_later, TaskboardApp._apply_cascade, TaskboardApp._outcome, KEYMAP
> LLR-5656.2 → TaskboardApp.action_week_earlier, TaskboardApp._apply_cascade, TaskboardApp._outcome, KEYMAP
> LLR-5656.3 → TaskboardApp.action_week_later, TaskboardApp.action_week_earlier, KEYMAP, TaskboardApp._outcome
> LLR-5657.1 → clean_line, WhenStripInput
> LLR-5657.2 → clean_line, WhenStripInput, echo_due
> LLR-5657.3 → clean_line, parse_when, WhenStripInput
> LLR-5657.4 → clean_line, WhenStrip, echo_due, baseline read_date_word, baseline refusal_notice
> LLR-5657.5 → echo_due, baseline read_date_word, baseline refusal_notice
> LLR-5658.1 → apply_plan, echo_due, TaskboardApp._commit_when
> LLR-5659.1 → KEYMAP, WhenStripInput, WhenStrip, TaskboardApp.check_action, TaskboardApp._on_when_changed
> LLR-5659.2 → WhenStrip, TaskboardApp._on_when_cancelled, TaskboardApp.check_action
> LLR-5659.3 → WhenStrip, TaskboardApp._on_when_submitted, TaskboardApp.check_action
> LLR-5659.4 → KEYMAP, TaskboardApp.check_action
> LLR-5659.5 → TaskboardApp.check_action, WhenStrip, TaskboardApp._on_when_cancelled
