# Code-Wire prototype — incC1 group G2 (app.py, views.py) — the section, its keys and the save

Only the differences from `graph-baseline-C1.cw.md`. Reads the G1 interfaces (COUNTRY_NAMES, calendar_setting, staged_calendar). TODAY Friday 2026-12-11; every example is in `incC1/examples/examples.json`.

## Nodes

TaskboardApp._stage_setup_state
req: HLR-5406, LLR-5406.2, LLR-5406.3
in: TaskboardApp self
out: dict state
func: CHANGED: also stage the calendar via `staged_calendar(board)`, converting the tuple to the I-C1-4 dict shape — `state["calendar"] = {"countries": list(on codes), "add": list(added dates), "drop": list(dropped dates)}` (R-E3-3)
module: taskboard/app.py
examples: (TC-5527) a board with no `calendar` → state["calendar"] == `{"countries": ["MX","US"], "add": [], "drop": []}`

TaskboardApp._setup_cursor_item
req: HLR-5401, HLR-5407, LLR-5407.4
in: TaskboardApp self
out: tuple[str, int, int] item
func: CHANGED: a fourth `calendar` section; its row count is `9 + len(add) + len(drop)` (working days, the five countries, the two group headings, the counters place, plus the date rows); the preview is never a cursor row (R-E1-23)
module: taskboard/app.py
examples: (TC-5534) default board → section `calendar`, max_rows `9`; the preview is not among the 9 rows

TaskboardApp.action_setup_section
req: HLR-5401, LLR-5401.3
in: TaskboardApp self
out: None
func: CHANGED: `cursor_section = (cursor_section + 1) % 4`, so `tab` cycles team → projects → roster → calendar → team
module: taskboard/app.py
examples: (TC-5503) from team, tab×3 → section `calendar`; tab×4 → `team`

TaskboardApp.action_setup_toggle
req: HLR-5403, HLR-5408, LLR-5403.1, LLR-5403.2, LLR-5408.1
in: TaskboardApp self
out: None
func: CHANGED: in the calendar section, `space` on a country row flips it between `on` and `off` in the staged state; on every other calendar row it changes nothing; every country off is allowed (nothing else warns)
module: taskboard/app.py
examples: (TC-5511) MX `on` → `off` → `on`; DE `off` → `on`
examples: (TC-5512) `space` on the `working days` row keeps `Mon–Fri`
examples: (TC-5536) MX and US toggled off → all five rows `off`, no warning

TaskboardApp.action_setup_add
req: HLR-5404, LLR-5404.1
in: TaskboardApp self
out: None
func: CHANGED: in the calendar section, `a` on the `own days off` or `not a day off` group opens a date `TextPrompt`, handled by `_on_setup_date_added`
module: taskboard/app.py
examples: (TC-5516) `a` on the `own days off` group → a date prompt opens

TaskboardApp._on_setup_date_added
req: HLR-5404, HLR-5405, LLR-5404.2, LLR-5404.3, LLR-5404.5, LLR-5405.1, LLR-5405.2, LLR-5405.3
in: TaskboardApp self; str? value
out: None
func: NEW: the date-prompt handler — reads `value` with `read_date_word`; `None` or empty stages nothing; a non-date shows `refusal_notice("date", text)` and stages nothing; the full-list check comes FIRST (R-E3-5): a full 366-date list refuses `Calendar: at most 366 dates in a list` even when the date is in the other list (both lists stay unchanged); a date already in that list refuses `Calendar: <Mon D YYYY> is already listed`; a date in the other list moves it (a date is never both added and dropped)
module: taskboard/app.py
examples: (TC-5517) value `2027-01-28` on `own days off` → staged `Jan 28 2027`
examples: (TC-5518) value `None` or empty → no row
examples: (TC-5520) value `banana` → `Not a date: date "banana" — use fri, +3d, +2w, jan 11, eom or YYYY-MM-DD`, no row
examples: (TC-5521) a full 366 list + `2027-01-01` → `Calendar: at most 366 dates in a list`, the list stays 366
examples: (TC-5522) `2027-01-28` already in `own days off` → `Calendar: Jan 28 2027 is already listed`
examples: (TC-5523) `2027-02-01` dropped, `a` `2027-02-01` on `own days off` → moves to `own days off`, leaves `not a day off`
examples: (TC-5523) `own days off` full (366) and `2027-02-01` dropped, `a` `2027-02-01` → `Calendar: at most 366 dates in a list`, both lists unchanged

TaskboardApp.action_setup_remove
req: HLR-5404, LLR-5404.4
in: TaskboardApp self
out: None
func: CHANGED: in the calendar section, `x` on a date row (added or dropped) removes that date from its list
module: taskboard/app.py
examples: (TC-5519) `x` on the added `Jan 28 2027` → removed

TaskboardApp.action_setup_save
req: HLR-5406, LLR-5406.1, LLR-5406.4
in: TaskboardApp self
out: None
func: CHANGED: on `ctrl+s`, write `settings["calendar"]` via `calendar_setting(old, countries, add, drop)`; until save, the edits live only in the staged copy (LLR-5406.1)
module: taskboard/app.py
examples: (TC-5529) MX off, DE on, add `2027-01-28` then `2027-01-27`, drop `2027-02-01` → the file holds `{"weekend":[5,6],"countries":["US","DE"],"add":["2027-01-27","2027-01-28"],"drop":["2027-02-01"]}`
examples: (TC-5526) toggle + add before `ctrl+s` → `board.settings["calendar"]` unchanged

TaskboardApp.action_setup_edit
req: HLR-5403, LLR-5403.3
in: TaskboardApp self
out: None
func: CHANGED: in the calendar section, `↵` (enter) acts as `space` on a country row and as `a` on a date-group row, and does nothing on the `working days` row or a date row (the `counters` row's `↵` is incC2's)
module: taskboard/app.py
examples: (TC-5513) `↵` on MX → flips `on`→`off`; `↵` on the `own days off` group → a prompt opens; `↵` on `working days` → nothing

render_setup
req: HLR-5401, HLR-5402, HLR-5407, LLR-5401.1, LLR-5401.2, LLR-5402.1, LLR-5402.2, LLR-5402.3, LLR-5402.4, LLR-5402.5, LLR-5407.1, LLR-5407.2, LLR-5407.3, LLR-5407.4, LLR-5407.5
in: dict? setup_state; board; int width = 68; int height = 0; TeamState? team_state = None
out: Text screen
func: CHANGED: the fourth `calendar` section after roster, its rows in order (working days `Mon–Fri`, the five country rows by name with `on`/`off`, the `own days off` and `not a day off` groups with their date rows, the `counters` place drawn inert as `counters   calendar days`, R-E1-33), and the `next off:` preview read from the staged state — up to five non-weekend dates within the next 366 days, fewer when there are fewer, or `next off: none` when there are none (R-E3-2), today read through the `models.date` seam `date.today()` as `board_calendar` does (R-E3-4), drawn but not selectable
module: taskboard/views.py
examples: (TC-5501) header holds `SETUP · team · projects · roster · calendar`
examples: (TC-5502) a `roster` heading before a `calendar` heading
examples: (TC-5506) first row `working days` `Mon–Fri`
examples: (TC-5507) the five rows `Mexico on`, `United States on`, `Germany off`, `India off`, `Czech Republic off` in order
examples: (TC-5508) added `2027-01-28` → a row `Jan 28 2027`
examples: (TC-5509) dropped `2027-02-01` → a row `Feb 1 2027`
examples: (TC-5510) dropped `2027-02-01` (MX on) → `Feb 1 2027 (Mexico)`; dropped `2027-12-25` (MX+US) → `Dec 25 2027 (Mexico)`; dropped `2027-10-04` → `Oct 4 2027`
examples: (TC-5531) default board → `next off: Dec 25 · Jan 1 · Jan 18 · Feb 1 · Feb 15`
examples: (TC-5532) US toggled off → `next off: Dec 25 · Jan 1 · Feb 1 · Mar 15 · Sep 16`
examples: (TC-5533) all countries off, nothing added or dropped → `next off: none`
examples: (TC-5534) the preview line is not a cursor row
examples: (TC-5535) every country off + added `2027-03-04` → `next off: Mar 4` (fewer than five)

## Entities

[Interface: calendar_setting]
desc: `calendar_setting(old, countries, add, drop) -> dict`, provided by G1

[Interface: staged_calendar]
desc: `staged_calendar(board) -> (countries, add, drop)`, provided by G1

[Interface: COUNTRY_NAMES]
desc: the five code→name pairs, provided by G1

## Edges

TaskboardApp._stage_setup_state ──▶ staged_calendar
TaskboardApp.action_setup_save ──▶ calendar_setting
TaskboardApp.action_setup_add ──▶ TaskboardApp._on_setup_date_added
TaskboardApp.action_setup_edit ──▶ TaskboardApp.action_setup_toggle
TaskboardApp.action_setup_edit ──▶ TaskboardApp.action_setup_add
TaskboardApp._on_setup_date_added ──▶ read_date_word
TaskboardApp._on_setup_date_added ──▶ refusal_notice
render_setup ──▶ COUNTRY_NAMES
render_setup ──▶ national_holidays
