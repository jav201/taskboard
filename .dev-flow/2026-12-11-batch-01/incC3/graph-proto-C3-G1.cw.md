# Code-Wire prototype — incC3 group G1 (models.py) — the country reader and the resolution

Only the differences from `graph-baseline-C3.cw.md`. Interface: I-C3-1 (provided here). TODAY
Friday 2026-12-11; every date is read from `examples/examples.json` (`holidays` v0.110,
national level, observed days included). R-E1-20: the moves already read `task_calendar`, so
the country resolution reaches them with no change to `action_due_bump`/`plan_move`.

## Nodes

country_code
req: LLR-5421.1, LLR-5421.2, LLR-5421.3
in: Any raw
out: str? code
func: NEW (I-C3-1): the lenient country reader — `raw` only when it is exactly one of `HOLIDAY_CODES` (`MX`, `US`, `DE`, `IN`, `CZ`), else `None`, never raising; a non-string, a string of another case, a control character, the empty string or any length all read `None`
module: taskboard/models.py
examples: (TC-5601) `"IN"` → `IN`; `"DE"` → `DE`; `"JP"` → None
examples: (TC-5602) `7`, `["IN"]`, `{"k": 1}`, `true`, `null` → None, the board loads
examples: (TC-5603) `"in"`, `"IN\x00"`, `""`, `"I" * 1_000_000` → None, no crash

_country_calendar
req: LLR-5422.3, LLR-5422.4
in: str code; int year
out: Calendar cal
func: NEW (I-C3-1): `Calendar(holidays=national_holidays((code,), year - 1, year + 8))` — the fixed weekend {5, 6} plus that ONE country's national holidays, observed days included; the board's own `add`/`drop` dates never enter it. `year` is threaded by the resolver from one `models.date` read (R-E3-9), the same window `board_calendar` uses
module: taskboard/models.py
examples: (TC-5613) an IN calendar: 2027-01-26 (Republic Day) off, 2026-12-25 (Christmas) off, 2027-01-18 (US MLK Day) working
examples: (TC-5614) a board whose `add` holds 2027-01-28 (a Thursday) → an IN calendar has 2027-01-28 working

task_calendar
req: LLR-5422.1, LLR-5422.4, LLR-5426.1, LLR-5426.2
in: Board board; Task task
out: Calendar cal
func: CHANGED: `country_code(task.extra.get("country"))` → `_country_calendar`, else the task's project's `country_code(project.extra.get("country"))` → `_country_calendar`, else `board_calendar(board)`. The board's own `add`/`drop` apply to the board calendar only. It reads `date.today()` once through the `models.date` seam and threads its year to `_country_calendar` (R-E3-9). The moves (`action_due_bump`, `plan_move`) already read this seam (R-E1-20), so they follow the country with no further change
module: taskboard/models.py
examples: (TC-5611) a task IN in a project without a country → 2027-01-26 off; a task without a country in a project DE → 2027-01-26 working; a task without a country, no project, on a MX+US board → 2027-01-26 working
examples: (TC-5614) a board whose `add` holds 2027-01-28 → the board calendar has 01-28 off, an IN task's calendar has 01-28 working
examples: (TC-5651) an IN task due 2027-01-25, `+` → 2027-01-27 (Republic Day 01-26 skipped); a task without a country due 01-25, `+` → 01-26
examples: (AT-5424) cascade `together`: A (no country) due 01-22 `+` → 01-25; its dependent B (IN) due 01-25 → 01-27

project_calendar
req: LLR-5422.2
in: Board board; str? project_id
out: Calendar cal
func: CHANGED: the project's `country_code(project.extra.get("country"))` → `_country_calendar`, else `board_calendar(board)`; the same single-year `models.date` read threaded to `_country_calendar` (R-E3-9)
module: taskboard/models.py
examples: (TC-5612) a project DE → 2026-12-26 (DE's Second Day of Christmas) off; a project without a country on a MX+US board → 2026-12-26 working

effective_country
req: LLR-5425.1, LLR-5425.3
in: Board board; Task task
out: str? code
func: NEW (I-C3-1, R-E3-8): `country_code(task.extra.get("country"))`, else the task's project's `country_code(project.extra.get("country"))`, else `None` — never the board's on codes. The gantt slot and the per-row shading read it
module: taskboard/models.py
examples: (TC-5641) task A (IN) → `IN`; task B (no country, no project) on a MX+US board → `None` (the board's codes do not apply)

calendar_names
req: LLR-5423.3, LLR-5424.2
in: Board board
out: str names
func: NEW (I-C3-2, R-E3-7): the board's on country names joined by ` + ` in `HOLIDAY_CODES` order, or `no national holidays` when the board has none on. Both dialogs' hints use it
module: taskboard/models.py
examples: (TC-5623) a board with MX and US on → `Mexico + United States`; a board with no country on → `no national holidays`

## Entities

[Interface: country seam (I-C3-1)]
desc: `country_code(raw) -> str | None`, `_country_calendar(code, year) -> Calendar` and `effective_country(board, task) -> str | None`, as pinned in `interfaces.md`

[Interface: calendar_names (I-C3-2)]
desc: `calendar_names(board) -> str`, the models.py half of I-C3-2, as pinned in `interfaces.md`

## Edges

task_calendar ──▶ country_code
task_calendar ──▶ _country_calendar
task_calendar ──▶ board_calendar
project_calendar ──▶ country_code
project_calendar ──▶ _country_calendar
project_calendar ──▶ board_calendar
effective_country ──▶ country_code
