# Code-Wire prototype — incC1 group G1 (dates.py, models.py) — the country names and the setting writer

Only the differences from `graph-baseline-C1.cw.md`. TODAY Friday 2026-12-11; every example is in `incC1/examples/examples.json`.

## Nodes

COUNTRY_NAMES
req: HLR-5402, HLR-5408, LLR-5402.2, LLR-5402.5, LLR-5408.2
in: none
out: dict[str, str] names
func: NEW: the five code→name pairs of R-E1-1, beside `HOLIDAY_CODES` (`dates.py:203`) — MX Mexico, US United States, DE Germany, IN India, CZ Czech Republic; the screen shows the name, the file keeps the code
module: taskboard/dates.py
examples: (TC-5507) `MX` → names `Mexico`; `US` → `United States`
examples: (TC-5510) `MX` first among the on countries for a shared holiday → `Mexico`

calendar_setting
req: HLR-5406, HLR-5408, LLR-5406.4, LLR-5408.2
in: dict? old; tuple[str, ...] countries; tuple[date, ...] add; tuple[date, ...] drop
out: dict setting
func: NEW: the setting writer — `weekend` `[5, 6]`; `countries` as the on codes in `HOLIDAY_CODES` order whatever the staged order, `[c for c in HOLIDAY_CODES if c in countries]` (R-E3-1); `add` and `drop` as sorted ISO strings without duplicates, each `[]` when empty (R-E1-25); a non-dict `old` is read as `{}` (R-E3-3); every other key of `old` (including `counters`) kept
module: taskboard/models.py
examples: (TC-5529) old `{}` countries `("US","DE")` add `(2027-01-28, 2027-01-27)` drop `(2027-02-01)` → setting `{"weekend":[5,6],"countries":["US","DE"],"add":["2027-01-27","2027-01-28"],"drop":["2027-02-01"]}`
examples: (TC-5529) old `{}` countries `("US","CZ","DE")` add `()` drop `()` → setting `"countries":["US","DE","CZ"]` (re-sorted to `HOLIDAY_CODES` order)
examples: (TC-5529) old `7` (non-dict) countries `("MX","US")` add `()` drop `()` → setting `{"weekend":[5,6],"countries":["MX","US"],"add":[],"drop":[]}`
examples: (TC-5529) old `{"weekend":[5,6],"countries":["MX"],"counters":"workdays"}` countries `("MX","US")` add `()` drop `()` → setting keeps `"counters":"workdays"`, writes `"add":[]` and `"drop":[]`

staged_calendar
req: HLR-5406, LLR-5406.2, LLR-5406.3
in: Board board
out: tuple(tuple[str, ...] countries, tuple[date, ...] add, tuple[date, ...] drop)
func: NEW: the lenient read of `settings["calendar"]` into the staged shape; a missing or non-dict entry stages the default (MX and US on, nothing added or dropped); reuses `_calendar_codes`/`_calendar_dates`, then re-sorts the codes by the `HOLIDAY_CODES` index (R-E3-1), so only valid codes (in `HOLIDAY_CODES` order, de-duplicated) and valid ISO dates are kept, at most 366 dates
module: taskboard/models.py
examples: (TC-5527) board with no `calendar` → countries `("MX","US")` add `()` drop `()`
examples: (TC-5528) board `{"calendar": 7}` → the default; `countries ["XX","US","MX","US"]` → `("MX","US")` (re-sorted to `HOLIDAY_CODES` order); `countries ["US","MX"]` → `("MX","US")`; `add ["banana","2027-01-28",123]` → `(2027-01-28)`

## Entities

[Interface: COUNTRY_NAMES]
desc: the five code→name pairs (R-E1-1), read by `render_setup` (G2)

[Interface: calendar_setting]
desc: `calendar_setting(old, countries, add, drop) -> dict`, called by `action_setup_save` (G2)

[Interface: staged_calendar]
desc: `staged_calendar(board) -> (countries, add, drop)`, called by `_stage_setup_state` (G2)

## Edges

staged_calendar ──▶ _calendar_codes
staged_calendar ──▶ _calendar_dates
