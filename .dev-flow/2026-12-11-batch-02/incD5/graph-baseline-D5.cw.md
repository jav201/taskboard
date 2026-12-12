# Code-Wire baseline — incD5 — the date fields' code at `770eb64`

The code incD5 touches, as it stands on `770eb64` (the echo is not built yet). The date-picker
mixin, both dialogs' date rows and key lines, and the shipped seats the new echo reads are here so
the prototype's differences have something to be differences from. Signatures and line numbers are
read from the tree; TODAY is Friday 2026-12-11 (`incD5/examples/examples.json`).

## Nodes

DatePickerMixin._open_calendar
req: to trace
in: DatePickerMixin self; str field_id
out: None
func: opens `CalendarModal` on the field's current text (`#<field_id>`'s stripped value, or None) and hands the picked `YYYY-MM-DD` to `_on_date_picked`
module: taskboard/modals.py
examples: `#f-start` holding `fri` → `CalendarModal` opens on `fri`

DatePickerMixin._on_date_picked
req: to trace
in: DatePickerMixin self; str field_id; str? result
out: None
func: writes the picked `YYYY-MM-DD` into `#<field_id>`'s value; a cancelled pick (None) writes nothing
module: taskboard/modals.py
examples: `f-start` result `2026-12-18` → `#f-start.value` `2026-12-18`

DatePickerMixin._read_dates
req: LLR-5112.1, LLR-5112.6, LLR-5112.7
in: DatePickerMixin self
out: tuple(str? start, str? due) dates
func: reads `#f-start` then `#f-due` with `read_date_word(date.today())`; the first unreadable text toasts `refusal_notice(field, text)` with `markup=False`, focuses that field and returns None; otherwise the two ISO strings, each None when its field is empty
module: taskboard/modals.py
examples: `#f-start` `fri` and `#f-due` `+3d` → `("2026-12-18", "2026-12-14")`
examples: `#f-start` `banana` → None, and the toast `Not a date: start "banana" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`
examples: both fields empty → `(None, None)`

TaskModal.compose
req: to trace
in: TaskModal self
out: ComposeResult widgets
func: the full-screen editor: `#task-head` (title, the presentation flag, `#f-team`), `#task-chips` (project, phase, priority, milestone, the optional class select, and `#f-start`/`#f-due` as 13x1 borderless date inputs with their calendar buttons), the notes and preview, the URLs and images rows, and `Static(id="task-keys")` at the foot
module: taskboard/modals.py
examples: a new task → `#f-start.placeholder` `start` and `#f-due.placeholder` `due`; `#task-keys` exists with no classes

TaskModal._fit_width
req: to trace
in: TaskModal self; int width
out: None
func: folds `#task-chips` below `TASK_CHIPS_ONE_ROW`, fixes or hides `#f-team`, and rewrites `#task-keys` with `key_line(TASK_KEYS minus alt+m when no class select, width - 2)` on every resize
module: taskboard/modals.py
examples: 140 columns → the key line reads `alt+s save   alt+i image   alt+t start   alt+d due   esc cancel`
examples: 80 columns → the key line is rebuilt for 78 cells (words drop from the right)

TaskModal.on_descendant_focus
req: to trace
in: TaskModal self; DescendantFocus event
out: None
func: closes the notes' `@` mention picker when the focus has left it; the date fields are not looked at
module: taskboard/modals.py
examples: `#f-start` taking the focus → nothing happens

TaskModal.on_select_changed
req: to trace
in: TaskModal self; Select.Changed event
out: None
func: on `#f-project` only, rewrites `#f-team`'s `Default` option to the new project's default country and keeps the operator's choice; no calendar is read
module: taskboard/modals.py
examples: `#f-project` set to a project whose country is IN → `#f-team`'s first option reads `Default (India)`

ProjectModal.compose
req: to trace
in: ProjectModal self
out: ComposeResult widgets
func: the 62-wide box: name, colour, status, pinned, `#f-start`/`#f-due` as 28x3 date inputs with `placeholder="optional"` inside `.date-row`, the `#f-team` select, the board hint, the linked-dates select, the buttons and the `.modal-keys` Label (`key_line([alt+s save, alt+t start, alt+d due, esc cancel], MODAL_KEYS_W)`)
module: taskboard/modals.py
examples: a new project → `#f-start.placeholder` `optional`; the key label is docked at the box's bottom, row 35 at 140x40

ProjectModal._save
req: LLR-5112.1
in: ProjectModal self
out: None
func: `_read_dates()` first — a refusal returns and the dialog stays; else dismisses with the dict of fields, `start_date`/`due_date` as the resolved ISO strings, `country` as `#f-team`'s code or None
module: taskboard/modals.py
examples: `fri`/`+3d` then save → `{"start_date": "2026-12-18", "due_date": "2026-12-14", ...}`

read_date_word
req: to trace
in: str text; date today
out: date? found
func: parses a date word (`today`/`tomorrow`/`eom`, `+Nd`/`+Nw`, `YYYY-MM-DD`, a weekday, a month-and-day name); None for an empty or spaces-only text; raises `DateWordError` for anything else
module: taskboard/dates.py
examples: text `fri` today `2026-12-11` → found `2026-12-18`
examples: text `banana` → raises `DateWordError`
examples: text `` → found `None`

refusal_notice
req: to trace
in: str field; str text
out: str notice
func: the exact refusal notice; the full form echoes `text` in quotes when it is at most 32 characters with no control character, else the short form drops it
module: taskboard/dates.py
examples: field `start` text `banana` → `Not a date: start "banana" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`

Calendar.is_workday
req: to trace
in: Calendar self; date d
out: bool workday
func: False when the day's weekday is in the calendar's weekend (`{5, 6}` by default) or the day is in its holiday set, else True
module: taskboard/dates.py
examples: `2026-12-18` → workday True; `2026-12-12` (a Saturday) → workday False

board_calendar
req: to trace
in: Board board
out: Calendar cal
func: the board's calendar: the fixed weekend `{5, 6}` plus the national holidays of `settings["calendar"]`'s kept countries (the default MX + US), its `add` dates minus its `drop` dates, over `date.today().year - 1 .. + 8`
module: taskboard/models.py
examples: the default board → `jan 18` is not a workday; `jan 26` is

project_calendar
req: to trace
in: Board board; str? project_id
out: Calendar cal
func: the project's own country's calendar when its `extra["country"]` is one of the five codes, else the board's; an unknown or None id reads the board's
module: taskboard/models.py
examples: a project whose country is IN → `jan 26` is not a workday; a project with no country → `jan 18` is not (the board's)

_country_calendar
req: to trace
in: str code; int year
out: Calendar cal
func: one country's calendar: the fixed weekend `{5, 6}` plus that country's national holidays (observed days included) over `year - 1 .. year + 8`; `lru_cache`d; the board's `add`/`drop` never enter it
module: taskboard/models.py
examples: code `IN` year `2026` → `jan 26` is not a workday; code `MX` year `2026` → `jan 18` is

country_code
req: to trace
in: raw
out: str? code
func: the lenient country reader: `raw` only when it is exactly one of `HOLIDAY_CODES`, else None, never raising
module: taskboard/models.py
examples: raw `IN` → `IN`; raw `in` → `None`; raw `None` → `None`

## Entities

[Interface: key line]
desc: the one line of keys a dialog prints — `#task-keys` (a Static, `modals.py:985`) in the task dialog and `.modal-keys` (a Label, `modals.py:1529`) in the project dialog; both are one row, already painted, and neither knows about the date fields

[Data: the dialog's date fields]
desc: `#f-start` and `#f-due` — 13x1 and borderless in the task dialog (`.date-input`, `taskboard.tcss:239-242`), 28x3 inside `.date-row` in the project dialog, placeholders `start`/`due` and `optional` respectively

## Edges

ProjectModal._save ──▶ DatePickerMixin._read_dates
ProjectModal.compose ──▶ [Interface: key line]
TaskModal.compose ──▶ [Interface: key line]
TaskModal._fit_width ──▶ [Interface: key line]
DatePickerMixin._open_calendar ──▶ [Data: the dialog's date fields]
DatePickerMixin._on_date_picked ──▶ [Data: the dialog's date fields]
DatePickerMixin._read_dates ──▶ read_date_word
DatePickerMixin._read_dates ──▶ refusal_notice
TaskModal.on_select_changed ──▶ country_code
project_calendar ──▶ board_calendar
_country_calendar ──▶ [Outside: the holidays package]
board_calendar ──▶ [Outside: the holidays package]
