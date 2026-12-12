# Code-Wire baseline — incC1 — the Setup section as it stands at `d8126ff`

The code in scope as it stands on `d8126ff` (incC1 not yet merged; the calendar section is the change). The reused date/calendar seats from incB2 and incB4 are included because the new setting writer and the date prompt build on them.

## Nodes

read_date_word
req: LLR-5404.2
in: str text; date today
out: date? found
func: parses the date word `text` (today/tomorrow/eom, `+Nd`/`+Nw`, `YYYY-MM-DD`, a weekday, or a month-and-day name); `None` for an empty or spaces-only field; raises `DateWordError` for anything else
module: taskboard/dates.py
examples: (TC-5517) text `2027-01-28` today `2026-12-11` → found `2027-01-28`

refusal_notice
req: LLR-5404.5
in: str field; str text
out: str notice
func: the exact refusal notice; the full form echoes `text` in quotes when it is at most 32 characters with no control character, else the short form drops it
module: taskboard/dates.py
examples: (TC-5520) field `date` text `banana` → `Not a date: date "banana" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`

national_holidays
req: LLR-5402.5
in: tuple[str, ...] codes; int first_year; int last_year
out: frozenset[date] days
func: the national holidays of `codes` over `first_year..last_year` (national level, observed days included); a code outside the five country codes is ignored; the `holidays` import is lazy and the result is cached
module: taskboard/dates.py
examples: (TC-5510) codes `("MX",)` 2026..2034 → holds `2027-02-01` and `2027-12-25`

_calendar_codes
req: LLR-5406.3
in: raw
out: tuple[str, ...] codes
func: the kept `countries`, lenient and bounded: not a list → `("MX", "US")`; a list → its first 10 entries that are exact strings among the five codes, de-duplicated in INPUT order (the two new functions re-sort by the `HOLIDAY_CODES` index after it, R-E3-1)
module: taskboard/models.py
examples: (TC-5528) raw `["XX","US","MX","US"]` → `("US","MX")` in input order, de-duplicated

_calendar_dates
req: LLR-5406.3
in: raw
out: tuple[date, ...] dates
func: the kept `add`/`drop` dates, lenient and bounded: not a list → none; else the first 366 entries that are exactly `YYYY-MM-DD` and that `date.fromisoformat` reads
module: taskboard/models.py
examples: (TC-5528) raw `["banana","2027-01-28",123]` → `(2027-01-28)`

TaskboardApp._stage_setup_state
req: to trace
in: TaskboardApp self
out: dict state
func: snapshots the team configuration into a staged dict (enabled, shared dir, sync interval, user id, projects, roster, cursor); no calendar is staged today
module: taskboard/app.py
examples: a board with team settings → a staged dict with `projects`, `roster`, `cursor_section` 0

TaskboardApp._setup_cursor_item
req: to trace
in: TaskboardApp self
out: tuple[str, int, int] item
func: returns (section, row, max_rows) for the setup cursor over three sections — `equipo` (5 rows), `proyectos`, `roster`
module: taskboard/app.py
examples: cursor_section 0 → `("equipo", row, 5)`; section 2 → `("roster", row, len(roster))`

TaskboardApp.action_setup_section
req: to trace
in: TaskboardApp self
out: None
func: `tab` cycles the active section, `(cursor_section + 1) % 3`
module: taskboard/app.py
examples: from section 2 → section 0 (three sections)

TaskboardApp.action_setup_edit
req: to trace
in: TaskboardApp self
out: None
func: `enter` edits the selected row — the shared folder, the sync interval, a project name or a member name; no calendar branch
module: taskboard/app.py
examples: enter on the shared-folder row → a `TextPrompt` opens

TaskboardApp.action_setup_toggle
req: to trace
in: TaskboardApp self
out: None
func: `space` toggles team mode, cycles the identity, or flips a project's shared flag; no calendar branch
module: taskboard/app.py
examples: space on the team-mode row → `enabled` flips

TaskboardApp.action_setup_add
req: to trace
in: TaskboardApp self
out: None
func: `a` opens a `TextPrompt` to add a roster member or a project; no calendar branch
module: taskboard/app.py
examples: a on the roster section → a `TextPrompt` for a member id opens

TaskboardApp.action_setup_remove
req: to trace
in: TaskboardApp self
out: None
func: `x` removes a roster member or a project; no calendar branch
module: taskboard/app.py
examples: x on a roster row → the member is removed

TaskboardApp.action_setup_save
req: to trace
in: TaskboardApp self
out: None
func: `ctrl+s` commits the staged team config to `team.json` and `board.settings` (`team_shared_dir`, `team_user_id`, `team_sync_interval`) and saves the board; no calendar write
module: taskboard/app.py
examples: ctrl+s with a shared dir → the team settings are written and the board saved

TaskboardApp.action_setup_exit
req: LLR-5406.5
in: TaskboardApp self
out: None
func: `esc` drops the staged state (`_setup_state = None`) and returns to the previous view, writing nothing
module: taskboard/app.py
examples: (TC-5530) toggle + add then esc → the board file is byte-identical

render_setup
req: to trace
in: dict? setup_state; board; int width = 68; int height = 0; TeamState? team_state = None
out: Text screen
func: the team setup screen — header `SETUP · team · projects · roster`, then the `team`, `team projects` and `roster` sections, then the key footer; no calendar section today
module: taskboard/views.py
examples: a staged team state → a screen with the three-section header and the key footer `tab section  ↵ edit  space toggle  a add  x remove  ctrl+s save  esc cancel`

## Edges

TaskboardApp.action_setup_toggle ──▶ TaskboardApp._setup_cursor_item
TaskboardApp.action_setup_edit ──▶ TaskboardApp._setup_cursor_item
TaskboardApp.action_setup_add ──▶ TaskboardApp._setup_cursor_item
TaskboardApp.action_setup_remove ──▶ TaskboardApp._setup_cursor_item
