# Code-Wire prototype — incD5 — the typed-date echo in the dialogs' key lines

Only the differences from `graph-baseline-D5.cw.md` (one group: `taskboard/modals.py`). The echo
lives in the dialog's key line while a date field has focus (R-E1-48), the calendar is the dialog's
current choices (R-E1-49), and the tones are `mut` / `soon` / `over` (R-E1-50). TODAY Friday
2026-12-11; every value is in `incD5/examples/examples.json`.

## Nodes

DATE_EXAMPLES
req: HLR-5545, LLR-5545.1
in: (none)
out: str examples
func: NEW: the one spelling of the examples line's tail, beside `DATE_KEYS` (`modals.py:452`) — `fri · +3d · jan 11 · eom · YYYY-MM-DD`; `echo_line` puts `<field>: ` in front of it. Beside it the fixed `DAY3`/`MON3` tables (`dates._WEEKDAYS`/`_MONTHS` shortened, never `strftime`), so the English names do not follow `LC_TIME`
module: taskboard/modals.py
examples: (TC-5874) none → examples `fri · +3d · jan 11 · eom · YYYY-MM-DD`

date_echo
req: HLR-5541, HLR-5542, HLR-5543, HLR-5544, LLR-5541.3, LLR-5541.5, LLR-5542.1, LLR-5542.2, LLR-5542.7, LLR-5543.1, LLR-5543.2, LLR-5543.3, LLR-5544.1
in: str text; date today; Calendar cal
out: Text? echo
func: NEW: the one echo builder, beside `DatePickerMixin` (`modals.py:385`) — `None` for an empty or spaces-only text; on `DateWordError` a `Text("not a date")` in `HEX["over"]`; else `Text("<Day Mon D>")` in `HEX["mut"]` (the names from the fixed `DAY3`/`MON3` tables beside `DATE_EXAMPLES`, never `strftime`), plus `" · off"` in `HEX["soon"]` when `not cal.is_workday(day)`; never a markup string, never a piece of the typed text
module: taskboard/modals.py
examples: (TC-5863) text `fri` today `2026-12-11` cal the default board's → echo `Fri Dec 18`, its span in `#8b98a5`
examples: (TC-5866) text `+3d` today `2026-12-11` cal the default board's → echo `Mon Dec 14`, no ` · off`
examples: (TC-5865) text `+2w` today `2026-12-11` cal the default board's → echo `Fri Dec 25 · off`, the ` · off` span in `#fbbf24`
examples: (TC-5879) text `fri` today `2026-12-11` cal the default board's → echo `Fri Dec 18`, its span in `#8b98a5`
examples: (TC-5883) text `sat` today `2026-12-11` cal the default board's → echo `Sat Dec 12 · off`, the ` · off` span in `#fbbf24`
examples: (TC-5870) text `banana` → echo `not a date`, its span in `#f43f5e` and not `#8b98a5`
examples: (TC-5869) text `banana` → echo `not a date`, its span in `#f43f5e`
examples: (TC-5871) text `"\x07banana"` → echo `not a date`
examples: (TC-5871) text 4,000 `x` → echo `not a date`
examples: (TC-5873) text `` → echo `None`
examples: (TC-5873) text `   ` (three spaces) → echo `None`

DatePickerMixin.date_field
req: HLR-5541, LLR-5541.1, LLR-5541.4, LLR-5541.6
in: DatePickerMixin self
out: str? field_id
func: NEW: `"f-start"` or `"f-due"` while that Input has the focus, else `None` — the one reading that decides whose echo the key line carries
module: taskboard/modals.py
examples: (TC-5861) `#f-start` focused → field_id `f-start`
examples: (TC-5864) `#f-name` focused, `#f-due` holding `fri` → field_id `None`

DatePickerMixin.echo_calendar
req: HLR-5542, LLR-5542.3
in: DatePickerMixin self
out: Calendar cal
func: NEW: the base seat — `board_calendar(self.board)`, the board's own calendar; both dialogs override it
module: taskboard/modals.py
examples: (TC-5867) the default board → `jan 18` is not a workday
examples: (TC-5867) a board with MX only on → `jan 18` is a workday

TaskModal.echo_calendar
req: HLR-5542, LLR-5542.4, LLR-5542.5, LLR-5542.6
in: TaskModal self
out: Calendar cal
func: NEW override (R-E1-49): `#f-team`'s code through `country_code` → `_country_calendar(code, date.today().year)`; else the id `#f-project` holds → `project_calendar(self.board, id)`; else `board_calendar(self.board)`; read on every echo, so a select change moves the suffix
module: taskboard/modals.py
examples: (TC-5868) `#f-team` Default, `#f-project` a project whose country is IN → `jan 26` is not a workday, `jan 18` is
examples: (TC-5868) `#f-team` Default, `#f-project` a project with no country → `jan 18` is not a workday
examples: (TC-5881) `#f-team` MX on the default board → `jan 18` is a workday, `jan 1` is not
examples: (TC-5882) `#f-team` Default then MX, `#f-project` the IN project → `jan 26` not a workday, then a workday

ProjectModal.echo_calendar
req: HLR-5542, LLR-5542.3, LLR-5542.5
in: ProjectModal self
out: Calendar cal
func: NEW override (R-E1-49): `#f-team`'s code → `_country_calendar(code, date.today().year)`; else `board_calendar(self.app.board)` — the project dialog holds no board of its own (`modals.py:1468-1473`)
module: taskboard/modals.py
examples: (TC-5867) `#f-team` Board on the default board → `jan 18` is not a workday
examples: (TC-5881) `#f-team` MX → `jan 18` is a workday, `jan 1` is not

DatePickerMixin.echo_line
req: HLR-5541, HLR-5543, HLR-5544, HLR-5545, LLR-5541.1, LLR-5541.3, LLR-5541.4, LLR-5541.5, LLR-5543.4, LLR-5545.1, LLR-5545.2
in: DatePickerMixin self; str field_id; int width
out: Text line
func: NEW: the key line's text for one date field — `<field> → ` in `HEX["mut"]` then `date_echo`'s pieces; `<field>: ` + `DATE_EXAMPLES` for an empty field (that whole line also `HEX["mut"]`); `today` is `date.today()` (the patched `modals.date` seam) and `width` is the key widget's own content width (`#task-keys` = `self.app.size.width - 2`, `.modal-keys` = `MODAL_KEYS_W`); assembled from `Text` pieces (never a markup string) and fitted to `width` (`truncate`)
module: taskboard/modals.py
examples: (TC-5861) field `f-start` `fri` width `138` → line `start → Fri Dec 18`
examples: (TC-5863) field `f-start` `2026-12-28` width `54` → line `start → Mon Dec 28`
examples: (TC-5864) field `f-due` `banana` width `54` → line `due → not a date`
examples: (TC-5874) field `f-due` empty width `54` → line `due: fri · +3d · jan 11 · eom · YYYY-MM-DD`
examples: (TC-5875) field `f-start` `fri` width `54` → the line holds `start → Fri Dec 18` and no `fri · +3d · jan 11`
examples: (TC-5872) field `f-start` `[LINK=http://e]x` width `54` → line `start → not a date`, no markup parse
examples: (AT-5544, root action_paste_text) `[LINK=http://e]x` pasted into `#f-start` → line `start → not a date`, the dialog still open
examples: (AT-5541, root on_input_changed) `#f-start` cleared after `fri` → line `start: fri · +3d · jan 11 · eom · YYYY-MM-DD` and no `Fri Dec 18`
examples: (AT-5543, root on_descendant_focus) a new project dialog's empty `#f-start` taking the focus → line `start: fri · +3d · jan 11 · eom · YYYY-MM-DD`

DatePickerMixin.show_echo
req: HLR-5541, HLR-5542, LLR-5541.1, LLR-5541.2, LLR-5541.4, LLR-5542.6, LLR-5546.1
in: DatePickerMixin self
out: None
func: NEW: remembers the key line's own content (`self._keys_under_echo = keys.content`) only when nothing is remembered (`_keys_under_echo is None`), then writes `echo_line` for `date_field()` into `.date-keys` on every call; `today` is `date.today()`, `width` the key widget's content width; nothing else in the dialog is touched — no board write, no field text (R-E3-11)
module: taskboard/modals.py
modify: [Interface: key line] (replace)
examples: (AT-5541, root on_descendant_focus) `#f-start` taking the focus and `fri` typed → the key line `start → Fri Dec 18`
examples: (AT-5542, root on_input_changed) `jan 18` with `#f-team` on Board → the key line `start → Mon Jan 18 · off`
examples: (TC-5862) `#f-start` focused, text `f` → the key line reads `start → not a date`
examples: (TC-5862) `#f-start` `fri` → the key line reads `start → Fri Dec 18`
examples: (TC-5882) `#f-start` `jan 26`, `#f-team` set to MX, `#f-start` focused again, no keystroke → the key line reads `start → Tue Jan 26`
examples: (TC-5876) `#f-start` `fri` then `banana` in `#f-due` → the board file's bytes unchanged, `#f-start.value` `fri`

DatePickerMixin.hide_echo
req: LLR-5541.6
in: DatePickerMixin self
out: None
func: NEW: puts the remembered key text back into `.date-keys`, forgets it, and re-fits the task dialog's keys (`_fit_width(self.app.size.width)`) for the width they return to; an echo never started (no remembered text) leaves the line alone (R-E3-11)
module: taskboard/modals.py
modify: [Interface: key line] (replace)
examples: (TC-5880) `#f-name` taking the focus from `#f-start` → the key line reads `alt+s save   alt+t start` and no `start →`

DatePickerMixin.on_input_changed
req: HLR-5541, LLR-5541.2, LLR-5541.4
in: DatePickerMixin self; Input.Changed event
out: None
func: NEW: `#f-start`/`#f-due` → `show_echo`; every other `Input.Changed` (`#f-name`, `#f-title`, `#f-team`, `#f-project`, `#md-name`, `#md-role`) returns at once — a `Select` posts `Select.Changed`, never `Input.Changed` (R-E3-12)
module: taskboard/modals.py
examples: (TC-5862) an event from `#f-start` → the key line is rewritten from the whole text (`start → Fri Dec 18` after `fri`)
examples: (TC-5861) an event from `#f-name` → the key line keeps its keys

DatePickerMixin.on_descendant_focus
req: HLR-5542, HLR-5545, LLR-5541.1, LLR-5542.6, LLR-5545.1
in: DatePickerMixin self; DescendantFocus event
out: None
func: NEW: a date field taking the focus → `show_echo`; any other focus move returns at once. Textual's dispatcher walks the classes and runs this handler by itself, so no dialog handler calls `super()` (R-E3-11); the echo `show_echo` writes reads the selects as they stand now, so a `Team`/`Project` change shows on the next focus (R-E3-12)
module: taskboard/modals.py
examples: (TC-5874) the empty `#f-start` taking the focus → the key line reads `start: fri · +3d · jan 11 · eom · YYYY-MM-DD`
examples: (TC-5861) `#f-name` taking the focus → the key line is unchanged

DatePickerMixin.on_descendant_blur
req: LLR-5541.6
in: DatePickerMixin self; DescendantBlur event
out: None
func: NEW: when no date field has the focus any more (`date_field()` is None) → `hide_echo`; a blur between the two date fields returns at once
module: taskboard/modals.py
examples: (TC-5880) the focus leaving `#f-due` for `#f-name` → the keys are back on the key line
examples: (TC-5864) the focus moving from `#f-start` to `#f-due` → the line reads `due → …`, the keys do not return

TaskModal._fit_width
req: LLR-5541.6
in: TaskModal self; int width
out: None
func: CHANGED: while a date field has the focus it leaves `.date-keys` to the echo (no `key_line` rewrite); otherwise it rebuilds the keys as today
module: taskboard/modals.py
examples: (TC-5880) 80 columns, no date field focused → the key line reads `alt+s save   alt+t start`
examples: (TC-5880) 80 columns, `#f-start` focused → the key line keeps `start → Fri Dec 18`

TaskModal.compose
req: LLR-5541.1
in: TaskModal self
out: ComposeResult widgets
func: CHANGED: `Static(id="task-keys")` (`modals.py:985`) gains `classes="date-keys"` — the selector the echo writes; the date fields and their 13x1 shape are untouched
module: taskboard/modals.py
examples: (TC-5861) a new task dialog → `#task-keys` carries the class `date-keys` and `#f-start` is still 13x1

ProjectModal.compose
req: HLR-5545, LLR-5541.1, LLR-5545.3
in: ProjectModal self
out: ComposeResult widgets
func: CHANGED: the two date `Input`s' placeholder becomes `start`/`due` (`modals.py:1500`, `1505`); the key Label gains `classes="modal-keys date-keys"` (`modals.py:1529`)
module: taskboard/modals.py
examples: (TC-5884) a new project dialog → `#f-start.placeholder` `start`, `#f-due.placeholder` `due`
examples: (TC-5861) a new project dialog → `.modal-keys` carries the class `date-keys`

DatePickerMixin._read_dates
req: HLR-5546, LLR-5546.2, LLR-5546.3
in: DatePickerMixin self
out: tuple(str? start, str? due) dates
func: UNCHANGED — the save pin (incB2): the echo is never read here; the shipped refusal and the resolved ISO strings are kept exactly as they are
module: taskboard/modals.py
examples: (TC-5878) `#f-start` `fri`, `#f-due` `+3d` → `("2026-12-18", "2026-12-14")`
examples: (TC-5877) `#f-start` `banana` → None, the toast `Not a date: start "banana" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`, nothing saved
examples: (AT-5543, root action_press_button) `#f-start` `banana`, `alt+s` → the same notice, the dialog stays, the board file's bytes unchanged
examples: (AT-5544, root action_press_button) a pasted 4,000-character due, `alt+s` → the short notice `Not a date: due — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`, nothing saved

## Entities

[Interface: key line]
desc: the dialog's one keys line, now the echo's only surface — `#task-keys` (Static) in the task dialog, `.modal-keys` (Label) in the project dialog; both carry the class `date-keys` and are written by `show_echo`/`hide_echo` alone. Its place, height and style do not change; the keys come back whole on blur

[Data: the dialog's date fields]
desc: `#f-start`/`#f-due` — read by `date_echo`'s caller (`echo_line` reads the field's whole text through `read_date_word`) and never written by the echo; their text is the save's only input

## Edges

on_input_changed ──▶ show_echo
on_descendant_focus ──▶ show_echo
on_descendant_blur ──▶ hide_echo
show_echo ──▶ DatePickerMixin.date_field
show_echo ──▶ DatePickerMixin.echo_calendar
show_echo ──▶ DatePickerMixin.echo_line
echo_line ──▶ date_echo
echo_line ──▶ DATE_EXAMPLES
echo_line ──▶ [Data: the dialog's date fields]
show_echo ──▶ [Interface: key line]
hide_echo ──▶ [Interface: key line]
TaskModal._fit_width ──▶ [Interface: key line]
when: no date field has the focus
TaskModal.echo_calendar ──▶ _country_calendar
TaskModal.echo_calendar ──▶ project_calendar
ProjectModal.echo_calendar ──▶ _country_calendar
ProjectModal.echo_calendar ──▶ board_calendar
date_echo ──▶ read_date_word
date_echo ──▶ Calendar.is_workday
